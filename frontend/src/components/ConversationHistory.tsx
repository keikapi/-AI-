import React, { useState, useEffect } from 'react';
import { ConversationResponse } from '../types';
import { ApiClient, getErrorMessage } from '../services/api';
import './ConversationHistory.css';

interface ConversationHistoryProps {
  userId: string;
  currentConversationId: string;
  onSelectConversation: (conversationId: string) => void;
}

/**
 * 左ペインに表示される会話履歴コンポーネント
 */
const ConversationHistory: React.FC<ConversationHistoryProps> = ({
  userId,
  currentConversationId,
  onSelectConversation
}) => {
  // 状態管理 - 初期値を空配列に設定
  const [conversations, setConversations] = useState<ConversationResponse[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>('');
  const [searchTerm, setSearchTerm] = useState<string>('');

  // コンポーネントマウント時に会話履歴を読み込み
  useEffect(() => {
    if (userId) {
      loadConversations();
    }
  }, [userId]);

  // 定期的に会話履歴を更新（5分ごと）
  useEffect(() => {
    if (!userId) return;

    const interval = setInterval(() => {
      loadConversations();
    }, 5 * 60 * 1000); // 5分

    return () => clearInterval(interval);
  }, [userId]);

  /**
   * 会話履歴を読み込み
   */
  const loadConversations = async () => {
    if (!userId) return;

    try {
      setIsLoading(true);
      setError('');

      const userConversations = await ApiClient.getConversations(userId);
      // 安全に配列を設定
      setConversations(userConversations || []);
    } catch (error) {
      console.error('会話履歴読み込みエラー:', error);
      setError(getErrorMessage(error));
      // エラー時は空配列を設定
      setConversations([]);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * 会話を選択
   */
  const handleConversationSelect = (conversationId: string) => {
    onSelectConversation(conversationId);
  };

  /**
   * 会話タイトルをフォーマット
   */
  const formatTitle = (title: string): string => {
    if (title.length <= 30) return title;
    return title.substring(0, 27) + '...';
  };

  /**
   * 会話の作成日時をフォーマット
   */
  const formatDate = (dateString: string): string => {
    try {
      const date = new Date(dateString);
      const now = new Date();
      const diffTime = Math.abs(now.getTime() - date.getTime());
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

      if (diffDays === 1) {
        return '今日';
      } else if (diffDays === 2) {
        return '昨日';
      } else if (diffDays <= 7) {
        return `${diffDays}日前`;
      } else {
        return date.toLocaleDateString('ja-JP', {
          month: 'short',
          day: 'numeric'
        });
      }
    } catch (error) {
      console.error('日付フォーマットエラー:', error);
      return dateString;
    }
  };

  /**
   * 検索フィルタリング - 安全な処理
   */
  const filteredConversations = conversations && conversations.length > 0 
    ? conversations.filter(conversation =>
        conversation.title.toLowerCase().includes(searchTerm.toLowerCase())
      )
    : [];

  // ローディング状態
  if (isLoading && conversations.length === 0) {
    return (
      <div className="conversation-history loading">
        <div className="loading-spinner"></div>
        <p>会話履歴を読み込み中...</p>
      </div>
    );
  }

  return (
    <div className="conversation-history">
      {/* ヘッダー */}
      <div className="conversation-header">
        <h2>会話履歴</h2>
        <button 
          onClick={loadConversations}
          className="refresh-button"
          title="更新"
        >
          🔄
        </button>
      </div>

      {/* 検索バー */}
      <div className="search-container">
        <input
          type="text"
          placeholder="会話を検索..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />
      </div>

      {/* エラーメッセージ */}
      {error && (
        <div className="error-message">
          <p>エラー: {error}</p>
          <button onClick={() => setError('')}>閉じる</button>
        </div>
      )}

      {/* 会話リスト */}
      <div className="conversations-list">
        {filteredConversations.length === 0 ? (
          <div className="no-conversations">
            <p>会話履歴がありません</p>
            <p>新しい会話を開始してください</p>
          </div>
        ) : (
          filteredConversations.map((conversation) => (
            <div
              key={conversation.id}
              className={`conversation-item ${
                conversation.id === currentConversationId ? 'active' : ''
              }`}
              onClick={() => handleConversationSelect(conversation.id)}
            >
              <div className="conversation-title">
                {formatTitle(conversation.title)}
              </div>
              <div className="conversation-meta">
                <span className="message-count">
                  {conversation.message_count}件
                </span>
                <span className="last-updated">
                  {formatDate(conversation.updated_at)}
                </span>
              </div>
            </div>
          ))
        )}
      </div>

      {/* 統計情報 */}
      {conversations && conversations.length > 0 && (
        <div className="conversation-stats">
          <p>合計: {conversations.length}件の会話</p>
        </div>
      )}
    </div>
  );
};

export default ConversationHistory;
