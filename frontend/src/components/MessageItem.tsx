import React from 'react';
import { Message } from '../types';
import './MessageItem.css';

interface MessageItemProps {
  message: Message;
}

const MessageItem: React.FC<MessageItemProps> = ({ message }) => {
  const formatTimestamp = (timestamp: string): string => {
    try {
      const date = new Date(timestamp);
      return date.toLocaleString('ja-JP', {
        month: 'numeric',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch (error) {
      return '時刻不明';
    }
  };

  const messageClass = `message-item ${message.message_type}-message`;
  const isUser = message.message_type === 'user';
  const iconClass = isUser ? 'user-icon' : 'ai-icon';
  const iconText = isUser ? '👤' : '🤖';

  return (
    <div className={messageClass}>
      <div className="message-header">
        <div className="message-icon">
          <span className={iconClass}>{iconText}</span>
        </div>
        <div className="message-author">
          {isUser ? 'あなた' : 'AI アシスタント'}
        </div>
        <div className="message-timestamp">
          {formatTimestamp(message.timestamp)}
        </div>
      </div>
      
      <div className="message-content">
        {message.content}
      </div>
      
      <div className="message-footer">
        <span className="sequence-number">
          #{message.sequence_number}
        </span>
      </div>
    </div>
  );
};

export default MessageItem;
