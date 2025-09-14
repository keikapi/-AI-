"""
データモデル定義
Pydanticを使用したAPIリクエスト・レスポンスの型定義
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
import uuid

# 基本モデル
class BaseResponse(BaseModel):
    """基本レスポンスモデル"""
    success: bool = True
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# チャット関連モデル
class ChatRequest(BaseModel):
    """チャットリクエストモデル"""
    conversation_id: str = Field(..., description="会話ID")
    user_message: str = Field(..., description="ユーザーメッセージ")
    user_id: str = Field(..., description="ユーザーID（セッションID）")

class ChatResponse(BaseModel):
    """チャットレスポンスモデル"""
    conversation_id: str = Field(..., description="会話ID")
    user_message: str = Field(..., description="ユーザーメッセージ")
    ai_response: str = Field(..., description="AI応答")
    timestamp: datetime = Field(..., description="タイムスタンプ")

# 会話関連モデル
class ConversationCreate(BaseModel):
    """会話作成リクエストモデル"""
    user_id: str = Field(..., description="ユーザーID（セッションID）")
    first_message: str = Field(..., description="最初のメッセージ")

class ConversationResponse(BaseModel):
    """会話レスポンスモデル"""
    id: str = Field(..., description="会話ID")
    user_id: str = Field(..., description="ユーザーID（セッションID）")
    title: str = Field(..., description="会話タイトル（最初のメッセージの要約）")
    created_at: datetime = Field(..., description="作成日時")
    updated_at: datetime = Field(..., description="更新日時")
    message_count: int = Field(..., description="メッセージ数")
    summary: str = Field(default="", description="会話の要約")

class ConversationUpdate(BaseModel):
    """会話更新モデル"""
    title: Optional[str] = Field(None, description="会話タイトル")
    message_count: Optional[int] = Field(None, description="メッセージ数")
    summary: Optional[str] = Field(None, description="会話の要約")
    updated_at: Optional[datetime] = Field(None, description="更新日時")

# メッセージ関連モデル
class MessageResponse(BaseModel):
    """メッセージレスポンスモデル"""
    id: str = Field(..., description="メッセージID")
    conversation_id: str = Field(..., description="会話ID")
    message_type: str = Field(..., description="メッセージタイプ（user/ai）")
    content: str = Field(..., description="メッセージ内容")
    timestamp: datetime = Field(..., description="タイムスタンプ")
    sequence_number: int = Field(..., description="シーケンス番号")

class MessageCreate(BaseModel):
    """メッセージ作成モデル"""
    conversation_id: str = Field(..., description="会話ID")
    message_type: str = Field(..., description="メッセージタイプ（user/ai）")
    content: str = Field(..., description="メッセージ内容")
    sequence_number: int = Field(..., description="シーケンス番号")

# 会話履歴関連モデル
class ConversationHistoryRequest(BaseModel):
    """会話履歴取得リクエストモデル"""
    user_id: str = Field(..., description="ユーザーID（セッションID）")

class ConversationHistoryResponse(BaseModel):
    """会話履歴レスポンスモデル"""
    conversations: List[ConversationResponse] = Field(..., description="会話一覧")

class ConversationDetailRequest(BaseModel):
    """会話詳細取得リクエストモデル"""
    conversation_id: str = Field(..., description="会話ID")
    user_id: str = Field(..., description="ユーザーID（セッションID）")

class ConversationDetailResponse(BaseModel):
    """会話詳細レスポンスモデル"""
    conversation: ConversationResponse = Field(..., description="会話情報")
    messages: List[MessageResponse] = Field(..., description="メッセージ一覧")

# 要約関連モデル
class SummaryRequest(BaseModel):
    """要約リクエストモデル"""
    conversation_id: str = Field(..., description="会話ID")
    messages: List[MessageResponse] = Field(..., description="要約対象メッセージ")
    existing_summary: Optional[str] = Field(None, description="既存の要約")

class SummaryResponse(BaseModel):
    """要約レスポンスモデル"""
    summary: str = Field(..., description="生成された要約")
    quality_score: float = Field(..., description="要約品質スコア（0-1）")
    contains_key_elements: bool = Field(..., description="重要要素が含まれているか")

# エラーレスポンス
class ErrorResponse(BaseResponse):
    """エラーレスポンスモデル"""
    success: bool = False
    error_code: Optional[str] = Field(None, description="エラーコード")
    details: Optional[str] = Field(None, description="エラー詳細")

# ユーティリティ関数
def generate_uuid() -> str:
    """UUIDを生成"""
    return str(uuid.uuid4())

def get_current_timestamp() -> datetime:
    """現在のタイムスタンプを取得"""
    return datetime.utcnow()
