/**
 * アプリケーション全体で使用する型定義
 */

// チャット機能の型定義
export interface ChatRequest {
  conversation_id: string;
  user_message: string;
  user_id: string;
}

export interface ChatResponse {
  conversation_id: string;
  user_message: string;
  ai_response: string;
  timestamp: string;
}

// 会話管理の型定義
export interface ConversationCreate {
  user_id: string;
  first_message: string;
}

export interface ConversationResponse {
  id: string;
  user_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
  summary: string;
}

// メッセージの型定義
export interface Message {
  id: string;
  conversation_id: string;
  message_type: 'user' | 'ai';
  content: string;
  timestamp: string;
  sequence_number: number;
}

// 会話履歴取得の型定義
export interface ConversationHistoryRequest {
  user_id: string;
}

export interface ConversationHistoryResponse {
  conversations: ConversationResponse[];
}

// 会話詳細取得の型定義
export interface ConversationDetailRequest {
  conversation_id: string;
  user_id: string;
}

export interface ConversationDetailResponse {
  conversation: ConversationResponse;
  messages: Message[];
}

// エラーハンドリングの型定義
export interface ApiError {
  detail: string;
  status_code: number;
}

// APIレスポンスの共通型
export interface ApiResponse<T> {
  data?: T;
  error?: ApiError;
  success: boolean;
}
