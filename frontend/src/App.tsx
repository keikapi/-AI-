import React, { useState, useEffect } from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import ConversationHistory from './components/ConversationHistory';
import { generateUserId } from './utils/userUtils';

// アプリケーションのメインコンポーネント
function App() {
  // ユーザーIDの状態管理（セッション管理）
  const [userId, setUserId] = useState<string>('');
  // 現在選択されている会話ID
  const [currentConversationId, setCurrentConversationId] = useState<string>('');
  // ローディング状態
  const [isLoading, setIsLoading] = useState<boolean>(true);

  // コンポーネントマウント時の初期化
  useEffect(() => {
    initializeApp();
  }, []);

  // アプリケーションの初期化
  const initializeApp = () => {
    try {
      // ローカルストレージからユーザーIDを取得
      const storedUserId = localStorage.getItem('chatbot_user_id');
      
      if (storedUserId && storedUserId.trim() !== '') {
        // 既存のユーザーIDを使用
        setUserId(storedUserId);
        console.log('既存のユーザーIDを使用:', storedUserId);
      } else {
        // 新しいユーザーIDを生成
        const newUserId = generateUserId();
        localStorage.setItem('chatbot_user_id', newUserId);
        setUserId(newUserId);
        console.log('新しいユーザーIDを生成:', newUserId);
      }
      
      setIsLoading(false);
    } catch (error) {
      console.error('アプリケーション初期化エラー:', error);
      // エラー時はデフォルトのユーザーIDを生成
      const fallbackUserId = generateUserId();
      setUserId(fallbackUserId);
      setIsLoading(false);
    }
  };

  // 新しい会話を開始
  const startNewConversation = () => {
    setCurrentConversationId('');
    console.log('新しい会話を開始');
  };

  // 会話を選択
  const selectConversation = (conversationId: string) => {
    if (conversationId && conversationId.trim() !== '') {
      setCurrentConversationId(conversationId);
      console.log('会話を選択:', conversationId);
    }
  };

  // 新しい会話が作成された時の処理
  const handleNewConversation = (conversationId: string) => {
    if (conversationId && conversationId.trim() !== '') {
      setCurrentConversationId(conversationId);
      console.log('新しい会話が作成されました:', conversationId);
    }
  };

  // ローディング中はローディング表示
  if (isLoading) {
    return (
      <div className="app-loading">
        <div className="loading-spinner"></div>
        <p>アプリケーションを初期化中...</p>
      </div>
    );
  }

  // ユーザーIDが設定されていない場合は初期化中として扱う
  if (!userId || userId.trim() === '') {
    return (
      <div className="app-loading">
        <div className="loading-spinner"></div>
        <p>ユーザーIDを初期化中...</p>
      </div>
    );
  }

  return (
    <div className="app">
      {/* ヘッダー */}
      <header className="app-header">
        <h1>生成AIチャットボット</h1>
        <button 
          className="new-conversation-btn"
          onClick={startNewConversation}
        >
          新しい会話
        </button>
      </header>

      {/* メインコンテンツ */}
      <main className="app-main">
        {/* 左ペイン：会話履歴 */}
        <aside className="conversation-sidebar">
          <ConversationHistory
            userId={userId}
            currentConversationId={currentConversationId}
            onSelectConversation={selectConversation}
          />
        </aside>

        {/* 右ペイン：チャットインターフェース */}
        <section className="chat-main">
          <ChatInterface
            userId={userId}
            conversationId={currentConversationId}
            onNewConversation={handleNewConversation}
          />
        </section>
      </main>
    </div>
  );
}

export default App; 
