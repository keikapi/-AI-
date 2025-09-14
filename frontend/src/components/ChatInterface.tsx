import React, { useState, useEffect, useRef } from 'react';
import { Message, ChatRequest, ConversationCreate } from '../types';
import { ApiClient, getErrorMessage } from '../services/api';
import MessageItem from './MessageItem';
import './ChatInterface.css';

interface ChatInterfaceProps {
  userId: string;
  conversationId: string;
  onNewConversation: (conversationId: string) => void;
}

/**
 * チャット機能のメインインターフェースコンポーネント
 */
const ChatInterface: React.FC<ChatInterfaceProps> = ({ 
  userId, 
  conversationId, 
  onNewConversation 
}) => {
  // 状態管理 - 初期値を空配列に設定
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputMessage, setInputMessage] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>('');
  const [isTyping, setIsTyping] = useState<boolean>(false);
  
  // メッセージエリアのスクロール用ref
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // 会話IDが変更されたときにメッセージを読み込み
  useEffect(() => {
    if (conversationId) {
      loadConversationMessages();
    } else {
      // 新しい会話の場合、メッセージをクリア
      setMessages([]);
      setError('');
    }
  }, [conversationId, userId]);

  // メッセージが追加されたときに自動スクロール
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  /**
   * 会話のメッセージを読み込み
   */
  const loadConversationMessages = async () => {
    if (!conversationId || !userId) return;
    
    try {
      setIsLoading(true);
      setError('');
      
      const conversationMessages = await ApiClient.getConversationMessages(
        conversationId, 
        userId
      );
      
      // 安全に配列を設定
      setMessages(conversationMessages || []);
    } catch (error) {
      console.error('メッセージ読み込みエラー:', error);
      setError(getErrorMessage(error));
      // エラー時は空配列を設定
      setMessages([]);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * メッセージを送信
   */
  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading || isTyping) return;
    
    const messageText = inputMessage.trim();
    setInputMessage('');
    
    try {
      let currentConversationId = conversationId;
      
      // 新しい会話の場合、まず会話を作成
      if (!currentConversationId) {
        setIsTyping(true);
        
        const conversationRequest: ConversationCreate = {
          user_id: userId,
          first_message: messageText
        };
        
        const newConversation = await ApiClient.createConversation(conversationRequest);
        currentConversationId = newConversation.id;
        
        // 親コンポーネントに新しい会話IDを通知
        onNewConversation(currentConversationId);
      }
      
      // ユーザーメッセージを一時的に追加（楽観的更新）
      const userMessage: Message = {
        id: `temp_${Date.now()}`,
        conversation_id: currentConversationId,
        message_type: 'user',
        content: messageText,
        timestamp: new Date().toISOString(),
        sequence_number: (messages?.length || 0) + 1
      };
      
      setMessages(prev => [...(prev || []), userMessage]);
      
      // AI応答を取得
      const chatRequest: ChatRequest = {
        conversation_id: currentConversationId,
        user_message: messageText,
        user_id: userId
      };
      
      const response = await ApiClient.sendChatMessage(chatRequest);
      
      // AI応答を追加
      const aiMessage: Message = {
        id: `ai_${Date.now()}`,
        conversation_id: currentConversationId,
        message_type: 'ai',
        content: response.ai_response,
        timestamp: new Date().toISOString(),
        sequence_number: (messages?.length || 0) + 2
      };
      
      setMessages(prev => [...(prev || []), aiMessage]);
      
      // メッセージを再読み込みして最新の状態を取得
      await loadConversationMessages();
      
    } catch (error) {
      console.error('メッセージ送信エラー:', error);
      setError(getErrorMessage(error));
      
      // エラー時は一時的なメッセージを削除
      setMessages(prev => (prev || []).filter(msg => !msg.id.startsWith('temp_')));
    } finally {
      setIsTyping(false);
    }
  };

  /**
   * メッセージエリアを最下部にスクロール
   */
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  /**
   * Enterキーでメッセージ送信（Shift+Enterで改行）
   */
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  /**
   * 入力フィールドにフォーカス
   */
  const focusInput = () => {
    inputRef.current?.focus();
  };

  // 新しい会話の場合の表示
  if (!conversationId) {
    return (
      <div className="chat-interface new-conversation">
        <div className="welcome-message">
          <div className="welcome-icon">
            <span role="img" aria-label="ロボット">🤖</span>
          </div>
          <h2>新しい会話を開始</h2>
          <p>下の入力欄にメッセージを入力して、AIとの会話を始めましょう。</p>
          <div className="welcome-features">
            <div className="feature-item">
              <span role="img" aria-label="電球">💡</span>
              <span>質問や相談を自由に</span>
            </div>
            <div className="feature-item">
              <span role="img" aria-label="チャット">💬</span>
              <span>自然な会話で学習</span>
            </div>
            <div className="feature-item">
              <span role="img" aria-label="時計">⏰</span>
              <span>24時間いつでも利用可能</span>
            </div>
          </div>
        </div>
        
        <div className="message-input-container">
          <div className="message-input-wrapper">
            <textarea
              ref={inputRef}
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="メッセージを入力してください..."
              className="message-input"
              rows={3}
            />
            <button
              onClick={sendMessage}
              disabled={!inputMessage.trim() || isLoading || isTyping}
              className="send-button"
            >
              {isTyping ? (
                <>
                  <span className="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </span>
                  AI応答生成中...
                </>
              ) : (
                <>
                  <span role="img" aria-label="送信">📤</span>
                  送信
                </>
              )}
            </button>
          </div>
          <div className="input-hint">
            <small>💡 Enterキーで送信、Shift+Enterで改行</small>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="chat-interface">
      {/* メッセージ表示エリア */}
      <div className="messages-container">
        {isLoading && (!messages || messages.length === 0) && (
          <div className="loading-messages">
            <div className="loading-spinner"></div>
            <p>メッセージを読み込み中...</p>
          </div>
        )}
        
        {error && (
          <div className="error-message">
            <span role="img" aria-label="警告">⚠️</span>
            <p>エラーが発生しました: {error}</p>
            <button onClick={() => setError('')} className="retry-button">
              <span role="img" aria-label="閉じる">✖️</span>
              閉じる
            </button>
          </div>
        )}
        
        {messages && messages.length === 0 && !isLoading && (
          <div className="no-messages">
            <span role="img" aria-label="チャット">💬</span>
            <p>まだメッセージがありません</p>
            <p>最初のメッセージを送信してみましょう！</p>
          </div>
        )}
        
        {messages && messages.map((message) => (
          <MessageItem key={message.id} message={message} />
        ))}
        
        {isTyping && (
          <div className="typing-indicator">
            <div className="typing-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <p>AIが応答を生成中...</p>
          </div>
        )}
        
        {/* スクロール用の要素 */}
        <div ref={messagesEndRef} />
      </div>

      {/* メッセージ入力エリア */}
      <div className="message-input-container">
        <div className="message-input-wrapper">
          <textarea
            ref={inputRef}
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="メッセージを入力してください..."
            className="message-input"
            rows={3}
          />
          <button
            onClick={sendMessage}
            disabled={!inputMessage.trim() || isLoading || isTyping}
            className="send-button"
          >
            <span role="img" aria-label="送信">📤</span>
            送信
          </button>
        </div>
        <div className="input-hint">
          <small>💡 Enterキーで送信、Shift+Enterで改行</small>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;
