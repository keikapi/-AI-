"""
チャットサービス
チャット機能のビジネスロジックを担当
"""

import logging
from typing import List, Optional
from datetime import datetime

from openai import AzureOpenAI

from config import settings
from database import get_conversations_container, get_messages_container
from models import (
    ChatResponse, 
    MessageCreate, 
    MessageResponse,
    SummaryRequest,
    SummaryResponse
)
from services.conversation_service import ConversationService
from services.summary_service import SummaryService

logger = logging.getLogger(__name__)

class ChatService:
    """チャット機能のビジネスロジックを担当するサービス"""
    
    def __init__(self):
        """初期化"""
        self.conversation_service = ConversationService()
        self.summary_service = SummaryService()
        
        # Azure OpenAIクライアントの初期化
        self.openai_client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version="2024-10-21",
            azure_endpoint=settings.azure_openai_endpoint
        )
    
    async def process_chat_message(
        self, 
        conversation_id: str, 
        user_message: str, 
        user_id: str
    ) -> ChatResponse:
        """
        チャットメッセージを処理し、AI応答を生成
        
        Args:
            conversation_id: 会話ID
            user_message: ユーザーメッセージ
            user_id: ユーザーID
        
        Returns:
            ChatResponse: チャットレスポンス
        """
        try:
            # 最初のメッセージかどうかをチェック
            is_first_message = await self._is_first_message(conversation_id, user_message)
            
            # 最初のメッセージでない場合のみ保存（重複を防ぐ）
            if not is_first_message:
                user_message_obj = await self._save_message(
                    conversation_id=conversation_id,
                    message_type="user",
                    content=user_message,
                    user_id=user_id
                )
            else:
                # 最初のメッセージの場合は既存のメッセージを取得
                user_message_obj = await self._get_first_message(conversation_id, user_message)
            
            # AI応答を生成
            ai_response = await self._generate_ai_response(
                conversation_id=conversation_id,
                user_message=user_message,
                user_id=user_id
            )
            
            # AI応答を保存
            ai_message_obj = await self._save_message(
                conversation_id=conversation_id,
                message_type="ai",
                content=ai_response,
                user_id=user_id
            )
            
            # 会話の更新（メッセージ数、更新日時）
            await self.conversation_service.update_conversation_metadata(
                conversation_id=conversation_id,
                user_id=user_id
            )
            
            # 要約処理のチェック（10回ごと）
            await self._check_and_process_summary(conversation_id, user_id)
            
            # 重複メッセージのクリーンアップ
            await self.cleanup_duplicate_messages(conversation_id)
            
            # レスポンスを返す
            return ChatResponse(
                conversation_id=conversation_id,
                user_message=user_message,
                ai_response=ai_response,
                timestamp=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"チャットメッセージ処理エラー: {str(e)}")
            raise
    
    async def _save_message(
        self, 
        conversation_id: str, 
        message_type: str, 
        content: str, 
        user_id: str
    ) -> MessageResponse:
        """
        メッセージを保存
        
        Args:
            conversation_id: 会話ID
            message_type: メッセージタイプ（user/ai）
            content: メッセージ内容
            user_id: ユーザーID
        
        Returns:
            MessageResponse: 保存されたメッセージ
        """
        try:
            # シーケンス番号を取得
            sequence_number = await self._get_next_sequence_number(conversation_id)
            
            # メッセージ作成
            message_data = MessageCreate(
                conversation_id=conversation_id,
                message_type=message_type,
                content=content,
                sequence_number=sequence_number
            )
            
            # データベースに保存
            messages_container = get_messages_container()
            message_doc = {
                "id": f"{message_type}_{datetime.utcnow().isoformat()}",
                "conversation_id": conversation_id,
                "message_type": message_type,
                "content": content,
                "timestamp": datetime.utcnow().isoformat(),
                "sequence_number": sequence_number
            }
            
            messages_container.create_item(body=message_doc)
            
            # レスポンスを返す
            return MessageResponse(
                id=message_doc["id"],
                conversation_id=conversation_id,
                message_type=message_type,
                content=content,
                timestamp=datetime.utcnow(),
                sequence_number=sequence_number
            )
            
        except Exception as e:
            logger.error(f"メッセージ保存エラー: {str(e)}")
            raise
    
    async def _get_next_sequence_number(self, conversation_id: str) -> int:
        """
        次のシーケンス番号を取得
        
        Args:
            conversation_id: 会話ID
        
        Returns:
            int: 次のシーケンス番号
        """
        try:
            messages_container = get_messages_container()
            
            # 既存のメッセージ数を取得
            query = "SELECT VALUE COUNT(1) FROM c WHERE c.conversation_id = @conversation_id"
            parameters = [{"name": "@conversation_id", "value": conversation_id}]
            
            result = list(messages_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            return result[0] + 1 if result else 1
            
        except Exception as e:
            logger.error(f"シーケンス番号取得エラー: {str(e)}")
            return 1
    
    async def _generate_ai_response(
        self, 
        conversation_id: str, 
        user_message: str, 
        user_id: str
    ) -> str:
        """
        AI応答を生成
        
        Args:
            conversation_id: 会話ID
            user_message: ユーザーメッセージ
            user_id: ユーザーID
        
        Returns:
            str: AI応答
        """
        try:
            # コンテキスト情報を取得
            context = await self._build_context(conversation_id, user_id)
            
            # システムプロンプト
            system_prompt = """あなたは親切で知識豊富なAIアシスタントです。
ユーザーの質問や相談に対して、丁寧で分かりやすい回答を提供してください。
必要に応じて、具体的な例や関連情報も含めて回答してください。"""
            
            # メッセージの構築
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # コンテキスト情報を追加
            if context:
                messages.append({"role": "system", "content": f"会話の文脈: {context}"})
            
            # ユーザーメッセージを追加
            messages.append({"role": "user", "content": user_message})
            
            # Azure OpenAIで応答を生成
            response = self.openai_client.chat.completions.create(
                model=settings.azure_openai_model,
                messages=messages,
                max_tokens=1000,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            logger.info(f"AI応答生成完了: {len(ai_response)}文字")
            
            return ai_response
            
        except Exception as e:
            logger.error(f"AI応答生成エラー: {str(e)}")
            # エラー時はフォールバック応答を返す
            return "申し訳ございません。現在、AI応答の生成に問題が発生しています。しばらく時間をおいてから再度お試しください。"
    
    async def _build_context(self, conversation_id: str, user_id: str) -> str:
        """
        会話のコンテキストを構築
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID
        
        Returns:
            str: コンテキスト情報
        """
        try:
            # 最新の要約情報を取得
            summary = await self.conversation_service.get_conversation_summary(
                conversation_id, user_id
            )
            
            # 直近10件のメッセージを取得
            recent_messages = await self._get_recent_messages(conversation_id, 10)
            
            context_parts = []
            
            # 要約情報を追加
            if summary:
                context_parts.append(f"会話の要約: {summary}")
            
            # 直近のメッセージを追加
            if recent_messages:
                message_context = "直近の会話:\n"
                for msg in recent_messages[-5:]:  # 最新5件のみ
                    role = "ユーザー" if msg.message_type == "user" else "AI"
                    message_context += f"{role}: {msg.content}\n"
                context_parts.append(message_context)
            
            return "\n\n".join(context_parts) if context_parts else ""
            
        except Exception as e:
            logger.error(f"コンテキスト構築エラー: {str(e)}")
            return ""
    
    async def _get_recent_messages(self, conversation_id: str, limit: int) -> List[MessageResponse]:
        """
        直近のメッセージを取得
        
        Args:
            conversation_id: 会話ID
            limit: 取得件数
        
        Returns:
            List[MessageResponse]: メッセージ一覧
        """
        try:
            messages_container = get_messages_container()
            
            query = """
            SELECT c.id, c.conversation_id, c.message_type, c.content, 
                   c.timestamp, c.sequence_number
            FROM c 
            WHERE c.conversation_id = @conversation_id
            ORDER BY c.sequence_number DESC
            OFFSET 0 LIMIT @limit
            """
            
            parameters = [
                {"name": "@conversation_id", "value": conversation_id},
                {"name": "@limit", "value": limit}
            ]
            
            results = list(messages_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            # シーケンス番号順にソート
            results.sort(key=lambda x: x["sequence_number"])
            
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
            
            return messages
            
        except Exception as e:
            logger.error(f"直近メッセージ取得エラー: {str(e)}")
            return []
    
    async def _check_and_process_summary(self, conversation_id: str, user_id: str):
        """
        要約処理のチェックと実行
        
        Args:
            conversation_id: 会話ID
            user_id: ユーザーID
        """
        try:
            # メッセージ数を確認
            message_count = await self._get_message_count(conversation_id)
            
            # 10回ごとに要約処理を実行
            if message_count % settings.summary_interval == 0:
                logger.info(f"要約処理を開始: 会話 {conversation_id}, メッセージ数 {message_count}")
                
                # 要約対象のメッセージを取得
                messages = await self._get_recent_messages(
                    conversation_id, 
                    settings.summary_interval
                )
                
                # 既存の要約を取得
                existing_summary = await self.conversation_service.get_conversation_summary(
                    conversation_id, user_id
                )
                
                # 要約を生成
                summary_request = SummaryRequest(
                    conversation_id=conversation_id,
                    messages=messages,
                    existing_summary=existing_summary
                )
                
                summary_response = await self.summary_service.generate_summary(summary_request)
                
                # 要約を保存
                if summary_response.contains_key_elements:
                    await self.conversation_service.update_conversation_summary(
                        conversation_id=conversation_id,
                        user_id=user_id,
                        summary=summary_response.summary
                    )
                    logger.info(f"要約処理完了: 会話 {conversation_id}")
                else:
                    logger.warning(f"要約品質が基準を満たしていません: 会話 {conversation_id}")
            
        except Exception as e:
            logger.error(f"要約処理チェックエラー: {str(e)}")
    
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
    
    async def _is_first_message(self, conversation_id: str, user_message: str) -> bool:
        """
        指定されたメッセージが最初のメッセージかどうかをチェック
        
        Args:
            conversation_id: 会話ID
            user_message: ユーザーメッセージ
        
        Returns:
            bool: 最初のメッセージの場合はTrue
        """
        try:
            messages_container = get_messages_container()
            
            # 最初のメッセージ（sequence_number=1）を取得
            query = """
            SELECT c.id, c.conversation_id, c.message_type, c.content, 
                   c.timestamp, c.sequence_number
            FROM c 
            WHERE c.conversation_id = @conversation_id AND c.sequence_number = 1
            """
            
            parameters = [{"name": "@conversation_id", "value": conversation_id}]
            
            results = list(messages_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            if results:
                first_message = results[0]
                # 内容とメッセージタイプが一致するかチェック
                return (first_message.get("content") == user_message and 
                       first_message.get("message_type") == "user")
            
            return False
            
        except Exception as e:
            logger.error(f"最初のメッセージチェックエラー: {str(e)}")
            return False
    
    async def _get_first_message(self, conversation_id: str, user_message: str) -> MessageResponse:
        """
        既存の最初のメッセージを取得
        
        Args:
            conversation_id: 会話ID
            user_message: ユーザーメッセージ
        
        Returns:
            MessageResponse: 最初のメッセージ
        """
        try:
            messages_container = get_messages_container()
            
            # 最初のメッセージ（sequence_number=1）を取得
            query = """
            SELECT c.id, c.conversation_id, c.message_type, c.content, 
                   c.timestamp, c.sequence_number
            FROM c 
            WHERE c.conversation_id = @conversation_id AND c.sequence_number = 1
            """
            
            parameters = [{"name": "@conversation_id", "value": conversation_id}]
            
            results = list(messages_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=False
            ))
            
            if results:
                result = results[0]
                return MessageResponse(
                    id=result["id"],
                    conversation_id=result["conversation_id"],
                    message_type=result["message_type"],
                    content=result["content"],
                    timestamp=datetime.fromisoformat(result["timestamp"]),
                    sequence_number=result["sequence_number"]
                )
            else:
                # 見つからない場合は新しく作成
                return await self._save_message(
                    conversation_id=conversation_id,
                    message_type="user",
                    content=user_message,
                    user_id=""
                )
                
        except Exception as e:
            logger.error(f"最初のメッセージ取得エラー: {str(e)}")
            # エラー時は新しく作成
            return await self._save_message(
                conversation_id=conversation_id,
                message_type="user",
                content=user_message,
                user_id=""
            )
    
    async def cleanup_duplicate_messages(self, conversation_id: str):
        """
        重複メッセージをクリーンアップ
        
        Args:
            conversation_id: 会話ID
        """
        try:
            messages_container = get_messages_container()
            
            # 重複メッセージを検出（同じ内容の連続するメッセージ）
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
            
            if len(results) < 2:
                return
            
            # 重複を検出して削除
            to_delete = []
            for i in range(len(results) - 1):
                current = results[i]
                next_msg = results[i + 1]
                
                # 同じ内容の連続するメッセージを検出
                if (current.get("content") == next_msg.get("content") and 
                    current.get("message_type") == next_msg.get("message_type")):
                    to_delete.append(next_msg["id"])
            
            # 重複メッセージを削除
            for message_id in to_delete:
                try:
                    messages_container.delete_item(
                        item=message_id,
                        partition_key=conversation_id
                    )
                    logger.info(f"重複メッセージを削除: {message_id}")
                except Exception as e:
                    logger.warning(f"重複メッセージの削除に失敗: {message_id}, error: {str(e)}")
            
            if to_delete:
                logger.info(f"重複メッセージのクリーンアップ完了: {len(to_delete)}件削除")
            
        except Exception as e:
            logger.error(f"重複メッセージクリーンアップエラー: {str(e)}")
