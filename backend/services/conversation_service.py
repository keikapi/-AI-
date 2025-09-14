"""
会話管理サービス
会話の作成、取得、更新を担当するサービス
"""

import logging
from typing import List, Optional
from datetime import datetime

from database import get_conversations_container, get_messages_container
from models import (
    ConversationCreate, 
    ConversationResponse, 
    ConversationUpdate,
    MessageResponse,
    generate_uuid,
    get_current_timestamp
)
from services.summary_service import SummaryService

logger = logging.getLogger(__name__)

class ConversationService:
    """会話管理のビジネスロジックを担当するサービス"""
    
    def __init__(self):
        """初期化"""
        self.summary_service = SummaryService()
    
    async def create_conversation(
        self, 
        user_id: str, 
        first_message: str,
        conversation_id: Optional[str] = None
    ) -> ConversationResponse:
        """
        新しい会話を作成
        
        Args:
            user_id: ユーザーID（セッションID）
            first_message: 最初のメッセージ
            conversation_id: 指定された会話ID（Noneの場合は自動生成）
        
        Returns:
            ConversationResponse: 作成された会話情報
        """
        try:
            # 会話IDを生成（指定されていない場合）
            if conversation_id is None:
                conversation_id = generate_uuid()
            current_time = get_current_timestamp()
            
            # 最初のメッセージを要約してタイトル化
            title = await self._generate_conversation_title(first_message)
            
            # 会話ドキュメントを作成
            conversation_doc = {
                "id": conversation_id,
                "user_id": user_id,
                "title": title,
                "created_at": current_time.isoformat(),
                "updated_at": current_time.isoformat(),
                "message_count": 0,  # メッセージはprocess_chat_messageでカウント
                "summary": ""
            }
            
            # データベースに保存
            conversations_container = get_conversations_container()
            conversations_container.create_item(body=conversation_doc)
            
            logger.info(f"会話作成完了: conversation_id={conversation_id}, user_id={user_id}")
            
            # レスポンスオブジェクトを作成
            return ConversationResponse(
                id=conversation_id,
                user_id=user_id,
                title=title,
                created_at=current_time,
                updated_at=current_time,
                message_count=0,  # メッセージはprocess_chat_messageでカウント
                summary=""
            )
            
        except Exception as e:
            logger.error(f"会話作成エラー: {str(e)}")
            raise
    
    async def conversation_exists(self, conversation_id: str, user_id: str) -> bool:
        """
        会話が存在するかチェック
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID
        
        Returns:
            bool: 会話が存在する場合はTrue
        """
        try:
            conversations_container = get_conversations_container()
            
            # 会話の存在チェック
            query = """
            SELECT c.id FROM c 
            WHERE c.id = @conversation_id AND c.user_id = @user_id
            """
            
            parameters = [
                {"name": "@conversation_id", "value": conversation_id},
                {"name": "@user_id", "value": user_id}
            ]
            
            results = list(conversations_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            return len(results) > 0
            
        except Exception as e:
            logger.error(f"会話存在チェックエラー: {str(e)}")
            return False
    
    async def get_conversations_by_user(self, user_id: str) -> List[ConversationResponse]:
        """
        指定されたユーザーの会話履歴一覧を取得
        
        Args:
            user_id: ユーザーID（セッションID）
        
        Returns:
            List[ConversationResponse]: 会話履歴のリスト
        """
        try:
            conversations_container = get_conversations_container()
            
            # ユーザーの会話一覧を取得（パーティションキー最適化）
            query = """
            SELECT c.id, c.title, c.created_at, c.updated_at, 
                   c.message_count, c.summary
            FROM c 
            WHERE c.user_id = @user_id
            ORDER BY c.updated_at DESC
            """
            
            parameters = [{"name": "@user_id", "value": user_id}]
            
            results = list(conversations_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            # デバッグ用：実際のデータ構造をログ出力
            if results:
                logger.info(f"データベースから取得したデータ構造: {list(results[0].keys())}")
                logger.info(f"サンプルデータ: {results[0]}")
            
            # ConversationResponseオブジェクトに変換
            conversations = []
            for result in results:
                try:
                    # データベースのフィールドが存在しない場合の安全な処理
                    conversation = ConversationResponse(
                        id=result.get("id", ""),
                        user_id=user_id,
                        title=result.get("title", "無題の会話"),  # デフォルト値を設定
                        created_at=datetime.fromisoformat(result.get("created_at", datetime.utcnow().isoformat())),
                        updated_at=datetime.fromisoformat(result.get("updated_at", datetime.utcnow().isoformat())),
                        message_count=result.get("message_count", 0),
                        summary=result.get("summary", "")
                    )
                    conversations.append(conversation)
                except Exception as e:
                    logger.warning(f"会話データの変換に失敗: {str(e)}, data: {result}")
                    # 破損したデータはスキップして続行
                    continue
            
            logger.info(f"会話履歴取得完了: user_id={user_id}, count={len(conversations)}")
            return conversations
            
        except Exception as e:
            logger.error(f"会話履歴取得エラー: {str(e)}")
            raise
    
    async def get_conversation_by_id(
        self, 
        conversation_id: str, 
        user_id: str
    ) -> Optional[ConversationResponse]:
        """
        指定されたIDの会話を取得
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID（セッションID）
        
        Returns:
            Optional[ConversationResponse]: 会話情報（存在しない場合はNone）
        """
        try:
            conversations_container = get_conversations_container()
            
            # 会話を取得（user_idによる検証付き）
            query = """
            SELECT c.id, c.user_id, c.title, c.created_at, c.updated_at, 
                   c.message_count, c.summary
            FROM c 
            WHERE c.id = @conversation_id AND c.user_id = @user_id
            """
            
            parameters = [
                {"name": "@conversation_id", "value": conversation_id},
                {"name": "@user_id", "value": user_id}
            ]
            
            results = list(conversations_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            if not results:
                logger.warning(f"会話が見つかりません: conversation_id={conversation_id}, user_id={user_id}")
                return None
            
            result = results[0]
            
            # ConversationResponseオブジェクトを作成
            conversation = ConversationResponse(
                id=result.get("id", ""),
                user_id=result.get("user_id", user_id),
                title=result.get("title", "無題の会話"),  # デフォルト値を設定
                created_at=datetime.fromisoformat(result.get("created_at", datetime.utcnow().isoformat())),
                updated_at=datetime.fromisoformat(result.get("updated_at", datetime.utcnow().isoformat())),
                message_count=result.get("message_count", 0),
                summary=result.get("summary", "")
            )
            
            logger.info(f"会話取得完了: conversation_id={conversation_id}")
            return conversation
            
        except Exception as e:
            logger.error(f"会話取得エラー: {str(e)}")
            raise
    
    async def get_conversation_messages(
        self, 
        conversation_id: str, 
        user_id: str
    ) -> List[MessageResponse]:
        """
        指定された会話のメッセージ一覧を取得
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID（セッションID）
        
        Returns:
            List[MessageResponse]: メッセージ一覧
        """
        try:
            # まず会話の存在確認とuser_id検証
            conversation = await self.get_conversation_by_id(conversation_id, user_id)
            if not conversation:
                logger.warning(f"会話が見つからないか、アクセス権限がありません: conversation_id={conversation_id}, user_id={user_id}")
                return []
            
            messages_container = get_messages_container()
            
            # メッセージ一覧を取得（シーケンス番号順）
            query = """
            SELECT c.id, c.conversation_id, c.message_type, c.content, 
                   c.timestamp, c.sequence_number
            FROM c 
            WHERE c.conversation_id = @conversation_id
            ORDER BY c.sequence_number ASC
            """
            
            parameters = [{"name": "@conversation_id", "value": conversation_id}]
            
            results = list(messages_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            # MessageResponseオブジェクトに変換
            messages = []
            for result in results:
                message = MessageResponse(
                    id=result["id"],
                    conversation_id=result["conversation_id"],
                    message_type=result["message_type"],
                    content=result["content"],
                    timestamp=datetime.fromisoformat(result["timestamp"]),
                    sequence_number=result["sequence_number"]
                )
                messages.append(message)
            
            logger.info(f"メッセージ取得完了: conversation_id={conversation_id}, count={len(messages)}")
            return messages
            
        except Exception as e:
            logger.error(f"メッセージ取得エラー: {str(e)}")
            raise
    
    async def update_conversation_metadata(
        self, 
        conversation_id: str, 
        user_id: str
    ):
        """
        会話のメタデータを更新（メッセージ数、更新日時）
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID（セッションID）
        """
        try:
            # メッセージ数を取得
            message_count = await self._get_message_count(conversation_id)
            
            # 会話を更新
            conversations_container = get_conversations_container()
            
            # パッチ操作で更新
            patch_operations = [
                {"op": "add", "path": "/message_count", "value": message_count},
                {"op": "add", "path": "/updated_at", "value": get_current_timestamp().isoformat()}
            ]
            
            conversations_container.patch_item(
                item=conversation_id,
                partition_key=user_id,
                patch_operations=patch_operations
            )
            
            logger.info(f"会話メタデータ更新完了: conversation_id={conversation_id}, message_count={message_count}")
            
        except Exception as e:
            logger.error(f"会話メタデータ更新エラー: {str(e)}")
            raise
    
    async def update_conversation_summary(
        self, 
        conversation_id: str, 
        user_id: str, 
        summary: str
    ):
        """
        会話の要約を更新
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID（セッションID）
            summary: 新しい要約
        """
        try:
            conversations_container = get_conversations_container()
            
            # パッチ操作で要約を更新
            patch_operations = [
                {"op": "add", "path": "/summary", "value": summary},
                {"op": "add", "path": "/updated_at", "value": get_current_timestamp().isoformat()}
            ]
            
            conversations_container.patch_item(
                item=conversation_id,
                partition_key=user_id,
                patch_operations=patch_operations
            )
            
            logger.info(f"会話要約更新完了: conversation_id={conversation_id}")
            
        except Exception as e:
            logger.error(f"会話要約更新エラー: {str(e)}")
            raise
    
    async def get_conversation_summary(
        self, 
        conversation_id: str, 
        user_id: str
    ) -> str:
        """
        会話の要約を取得
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID（セッションID）
        
        Returns:
            str: 要約内容（存在しない場合は空文字列）
        """
        try:
            conversation = await self.get_conversation_by_id(conversation_id, user_id)
            if not conversation:
                return ""
            
            return conversation.summary or ""
            
        except Exception as e:
            logger.error(f"要約取得エラー: {str(e)}")
            return ""
    
    async def _generate_conversation_title(self, first_message: str) -> str:
        """
        最初のメッセージから会話タイトルを生成
        
        Args:
            first_message: 最初のメッセージ
        
        Returns:
            str: 生成されたタイトル
        """
        try:
            # 簡易的なタイトル生成（実際の実装ではAI要約を使用）
            if len(first_message) <= 30:
                return first_message
            
            # 30文字以内に切り詰めて「...」を追加
            return first_message[:27] + "..."
            
        except Exception as e:
            logger.error(f"タイトル生成エラー: {str(e)}")
            return "新しい会話"
    
    
    async def _get_message_count(self, conversation_id: str) -> int:
        """
        会話のメッセージ数を取得
        
        Args:
            conversation_id: 会話ID
        
        Returns:
            int: メッセージ数
        """
        try:
            messages_container = get_messages_container()
            
            query = "SELECT VALUE COUNT(1) FROM c WHERE c.conversation_id = @conversation_id"
            parameters = [{"name": "@conversation_id", "value": conversation_id}]
            
            result = list(messages_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            return result[0] if result else 0
            
        except Exception as e:
            logger.error(f"メッセージ数取得エラー: {str(e)}")
            return 0
