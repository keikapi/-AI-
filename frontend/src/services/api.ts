/**
 * バックエンドAPIとの通信を担当するAPIクライアント
 */

import axios, { AxiosResponse, AxiosError } from 'axios';
import {
  ChatRequest,
  ChatResponse,
  ConversationCreate,
  ConversationResponse,
  ConversationHistoryRequest,
  ConversationHistoryResponse,
  ConversationDetailRequest,
  ConversationDetailResponse,
  Message,
  ApiError,
  ApiResponse
} from '../types';

// APIクライアントの設定
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

// Axiosインスタンスの作成
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30秒
  headers: {
    'Content-Type': 'application/json',
  },
});

// レスポンスインターセプター
apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error: AxiosError) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// エラーメッセージの取得
export const getErrorMessage = (error: any): string => {
  if (axios.isAxiosError(error)) {
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    }
    if (error.response?.status === 404) {
      return 'リソースが見つかりません';
    }
    if (error.response?.status === 500) {
      return 'サーバーエラーが発生しました';
    }
    if (error.code === 'ECONNABORTED') {
      return 'リクエストがタイムアウトしました';
    }
    return error.message || 'ネットワークエラーが発生しました';
  }
  return error?.message || '予期しないエラーが発生しました';
};

// APIクライアントクラス
export class ApiClient {
  /**
   * チャットメッセージを送信
   */
  static async sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
    try {
      const response = await apiClient.post<ChatResponse>('/api/chat', request);
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  /**
   * 新規会話を作成
   */
  static async createConversation(request: ConversationCreate): Promise<ConversationResponse> {
    try {
      const response = await apiClient.post<ConversationResponse>('/api/conversations', request);
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  /**
   * ユーザーの会話履歴一覧を取得
   */
  static async getConversations(userId: string): Promise<ConversationResponse[]> {
    try {
      const response = await apiClient.get<ConversationHistoryResponse>(`/api/conversations?user_id=${userId}`);
      return response.data.conversations;
    } catch (error) {
      throw error;
    }
  }

  /**
   * 特定の会話の詳細とメッセージを取得
   */
  static async getConversationDetail(conversationId: string, userId: string): Promise<ConversationDetailResponse> {
    try {
      const response = await apiClient.get<ConversationDetailResponse>(
        `/api/conversations/${conversationId}?user_id=${userId}`
      );
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  /**
   * 特定の会話のメッセージ一覧を取得
   */
  static async getConversationMessages(conversationId: string, userId: string): Promise<Message[]> {
    try {
      const response = await apiClient.get<ConversationDetailResponse>(
        `/api/conversations/${conversationId}?user_id=${userId}`
      );
      return response.data.messages;
    } catch (error) {
      throw error;
    }
  }

  /**
   * 会話を削除
   */
  static async deleteConversation(conversationId: string, userId: string): Promise<void> {
    try {
      await apiClient.delete(`/api/conversations/${conversationId}?user_id=${userId}`);
    } catch (error) {
      throw error;
    }
  }
}

// デフォルトエクスポート
export default ApiClient;
