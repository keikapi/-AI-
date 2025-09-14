"""
生成AIチャットボットアプリケーション - メインファイル
FastAPIアプリケーションのエントリーポイント
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager
import logging

from config import settings, validate_settings
from database import init_database, close_database
from models import (
    ChatRequest, 
    ChatResponse, 
    ConversationCreate, 
    ConversationResponse,
    ConversationHistoryResponse,
    ConversationDetailResponse,
    MessageResponse
)
from services.chat_service import ChatService
from services.conversation_service import ConversationService

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """アプリケーションのライフサイクル管理"""
    # 起動時の処理
    logger.info("アプリケーション起動中...")
    
    # 設定値の検証
    try:
        validate_settings()
        logger.info("設定値の検証完了")
    except ValueError as e:
        logger.error(f"設定値の検証に失敗: {str(e)}")
        raise
    
    # データベース初期化
    await init_database()
    logger.info("データベース接続完了")
    
    yield
    # 終了時の処理
    logger.info("アプリケーション終了中...")
    await close_database()
    logger.info("データベース接続をクローズしました")

# FastAPIアプリケーションの作成
app = FastAPI(
    title="生成AIチャットボットAPI",
    description="Azure OpenAIとAzure CosmosDBを使用したチャットボットアプリケーション",
    version="1.0.0",
    lifespan=lifespan
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React開発サーバー
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# サービスインスタンスの作成
chat_service = ChatService()
conversation_service = ConversationService()

@app.get("/")
async def root():
    """ヘルスチェック用エンドポイント"""
    return {"message": "生成AIチャットボットAPI", "status": "running"}

@app.get("/health")
async def health_check():
    """ヘルスチェック用エンドポイント"""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    チャットメッセージを送信し、AI応答を生成
    
    Args:
        request: チャットリクエスト（会話ID、ユーザーメッセージ、ユーザーID）
    
    Returns:
        ChatResponse: AI応答と会話情報
    """
    try:
        response = await chat_service.process_chat_message(
            conversation_id=request.conversation_id,
            user_message=request.user_message,
            user_id=request.user_id
        )
        return response
    except Exception as e:
        logger.error(f"チャット処理エラー: {str(e)}")
        raise HTTPException(status_code=500, detail=f"チャット処理中にエラーが発生しました: {str(e)}")

@app.post("/api/conversations", response_model=ConversationResponse)
async def create_conversation(request: ConversationCreate):
    """
    新しい会話を作成（オプション）
    
    注意: 通常は /api/chat エンドポイントを使用してください。
    このエンドポイントは、事前に会話を作成したい場合のみ使用してください。
    会話が存在しない場合、/api/chat で自動的に会話が作成されます。
    
    Args:
        request: 会話作成リクエスト（ユーザーID、最初のメッセージ）
    
    Returns:
        ConversationResponse: 作成された会話情報
    """
    try:
        response = await conversation_service.create_conversation(
            user_id=request.user_id,
            first_message=request.first_message
        )
        return response
    except Exception as e:
        logger.error(f"会話作成エラー: {str(e)}")
        raise HTTPException(status_code=500, detail=f"会話作成中にエラーが発生しました: {str(e)}")

@app.get("/api/conversations", response_model=ConversationHistoryResponse)
async def get_conversations(user_id: str = Query(..., description="ユーザーID（セッションID）")):
    """
    指定されたユーザーの会話履歴一覧を取得
    
    Args:
        user_id: ユーザーID（セッションID）
    
    Returns:
        ConversationHistoryResponse: 会話履歴一覧
    """
    try:
        conversations = await conversation_service.get_conversations_by_user(user_id)
        return ConversationHistoryResponse(conversations=conversations)
    except Exception as e:
        logger.error(f"会話履歴取得エラー: {str(e)}")
        raise HTTPException(status_code=500, detail=f"会話履歴取得中にエラーが発生しました: {str(e)}")

@app.get("/api/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation_detail(
    conversation_id: str,
    user_id: str = Query(..., description="ユーザーID（セッションID）")
):
    """
    指定された会話の詳細とメッセージ一覧を取得
    
    Args:
        conversation_id: 会話ID
        user_id: ユーザーID（セッションID）
    
    Returns:
        ConversationDetailResponse: 会話詳細とメッセージ一覧
    """
    try:
        # 会話情報を取得
        conversation = await conversation_service.get_conversation_by_id(
            conversation_id, user_id
        )
        
        if not conversation:
            raise HTTPException(status_code=404, detail="会話が見つかりません")
        
        # メッセージ一覧を取得
        messages = await conversation_service.get_conversation_messages(
            conversation_id, user_id
        )
        
        return ConversationDetailResponse(
            conversation=conversation,
            messages=messages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"会話詳細取得エラー: {str(e)}")
        raise HTTPException(status_code=500, detail=f"会話詳細取得中にエラーが発生しました: {str(e)}")

@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    user_id: str = Query(..., description="ユーザーID（セッションID）")
):
    """
    指定された会話を削除
    
    Args:
        conversation_id: 会話ID
        user_id: ユーザーID（セッションID）
    
    Returns:
        dict: 削除結果
    """
    try:
        # 会話の存在確認とuser_id検証
        conversation = await conversation_service.get_conversation_by_id(
            conversation_id, user_id
        )
        
        if not conversation:
            raise HTTPException(status_code=404, detail="会話が見つかりません")
        
        await conversation_service.delete_conversation(conversation_id, user_id)
        return {"message": "会話を削除しました"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"会話削除エラー: {str(e)}")
        raise HTTPException(status_code=500, detail=f"会話削除中にエラーが発生しました: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
