"""
要約サービス
会話の要約生成と品質管理を担当するサービス
"""

import logging
from typing import List, Optional
from datetime import datetime

from openai import AzureOpenAI

from config import settings
from models import (
    SummaryRequest, 
    SummaryResponse, 
    MessageResponse
)

logger = logging.getLogger(__name__)

class SummaryService:
    """要約機能のビジネスロジックを担当するサービス"""
    
    def __init__(self):
        """初期化"""
        # Azure OpenAIクライアントの初期化
        self.openai_client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version="2024-10-21",
            azure_endpoint=settings.azure_openai_endpoint
        )
    
    async def generate_summary(self, request: SummaryRequest) -> SummaryResponse:
        """
        会話の要約を生成
        
        Args:
            request: 要約リクエスト
        
        Returns:
            SummaryResponse: 生成された要約
        """
        try:
            # 要約対象のメッセージを準備
            messages_text = self._prepare_messages_for_summary(request.messages)
            
            # 既存の要約がある場合は追加情報として含める
            context_info = ""
            if request.existing_summary:
                context_info = f"\n\n既存の要約: {request.existing_summary}"
            
            # 要約プロンプトを構築
            summary_prompt = self._build_summary_prompt(messages_text, context_info)
            
            # Azure OpenAI APIを呼び出して要約を生成
            summary = await self._call_openai_for_summary(summary_prompt)
            
            if not summary:
                logger.error("要約生成に失敗しました")
                # フォールバック要約を返す
                return SummaryResponse(
                    summary="要約の生成に失敗しました",
                    quality_score=0.0,
                    contains_key_elements=False
                )
            
            # 要約の品質をチェック
            quality_score, contains_key_elements = await self._evaluate_summary_quality(
                summary, request.messages
            )
            
            # 品質が低い場合は再生成を試行
            if quality_score < 0.7 or not contains_key_elements:
                logger.warning(f"要約品質が低いため再生成を試行: score={quality_score}, key_elements={contains_key_elements}")
                summary = await self._regenerate_summary_with_improved_prompt(
                    request.messages, request.existing_summary
                )
                
                if summary:
                    # 再生成された要約の品質を再評価
                    quality_score, contains_key_elements = await self._evaluate_summary_quality(
                        summary, request.messages
                    )
            
            logger.info(f"要約生成完了: conversation_id={request.conversation_id}, quality_score={quality_score}")
            
            return SummaryResponse(
                summary=summary,
                quality_score=quality_score,
                contains_key_elements=contains_key_elements
            )
            
        except Exception as e:
            logger.error(f"要約生成エラー: {str(e)}")
            # エラー時はフォールバック要約を返す
            return SummaryResponse(
                summary="要約の生成中にエラーが発生しました",
                quality_score=0.0,
                contains_key_elements=False
            )
    
    def _prepare_messages_for_summary(self, messages: List[MessageResponse]) -> str:
        """
        要約用にメッセージを準備
        
        Args:
            messages: メッセージのリスト
        
        Returns:
            str: 要約用のテキスト
        """
        try:
            if not messages:
                return ""
            
            # メッセージを時系列順に並べてテキスト化
            messages_text = ""
            for message in messages:
                role = "ユーザー" if message.message_type == "user" else "AI"
                messages_text += f"{role}: {message.content}\n\n"
            
            return messages_text.strip()
            
        except Exception as e:
            logger.error(f"メッセージ準備エラー: {str(e)}")
            return ""
    
    def _build_summary_prompt(self, messages_text: str, context_info: str) -> str:
        """
        要約用のプロンプトを構築
        
        Args:
            messages_text: メッセージテキスト
            context_info: 既存の要約などのコンテキスト情報
        
        Returns:
            str: 要約用プロンプト
        """
        prompt = f"""以下の会話の内容を要約してください。

会話内容:
{messages_text}

{context_info}

要約の要件:
1. 会話の主要な話題や要点を簡潔にまとめる
2. 重要な決定事項や結論があれば含める
3. ユーザーの主要な質問や要望を明確にする
4. 200文字以内でまとめる

要約:"""

        return prompt
    
    async def _call_openai_for_summary(self, prompt: str) -> str:
        """
        Azure OpenAI APIを呼び出して要約を生成
        
        Args:
            prompt: 要約用プロンプト
        
        Returns:
            str: 生成された要約
        """
        try:
            # Azure OpenAIで要約を生成
            response = self.openai_client.chat.completions.create(
                model=settings.azure_openai_model,
                messages=[
                    {"role": "system", "content": "あなたは会話の要約を専門とするAIアシスタントです。会話の要点を簡潔で分かりやすくまとめてください。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            summary = response.choices[0].message.content
            logger.info(f"要約生成完了: {len(summary)}文字")
            
            return summary
            
        except Exception as e:
            logger.error(f"OpenAI API呼び出しエラー: {str(e)}")
            return ""
    
    async def _evaluate_summary_quality(
        self, 
        summary: str, 
        messages: List[MessageResponse]
    ) -> tuple[float, bool]:
        """
        要約の品質を評価
        
        Args:
            summary: 生成された要約
            messages: 元のメッセージ一覧
        
        Returns:
            tuple[float, bool]: (品質スコア, 重要要素の包含有無)
        """
        try:
            # 簡易的な品質評価（実際の実装ではより詳細な評価を行う）
            quality_score = 0.0
            contains_key_elements = False
            
            # 要約の長さチェック
            if 50 <= len(summary) <= 300:
                quality_score += 0.3
            elif 20 <= len(summary) < 50:
                quality_score += 0.2
            
            # 重要キーワードのチェック
            key_words = self._extract_key_words(messages)
            summary_lower = summary.lower()
            
            found_key_words = 0
            for word in key_words:
                if word.lower() in summary_lower:
                    found_key_words += 1
            
            if found_key_words > 0:
                quality_score += 0.4
                contains_key_elements = True
            
            # 要約の構造チェック
            if "。" in summary or "、" in summary:
                quality_score += 0.2
            
            # 要約の一貫性チェック
            if not self._has_contradictions(summary, messages):
                quality_score += 0.1
            
            logger.info(f"要約品質評価: score={quality_score:.2f}, key_elements={contains_key_elements}")
            
            return quality_score, contains_key_elements
            
        except Exception as e:
            logger.error(f"品質評価エラー: {str(e)}")
            return 0.0, False
    
    def _extract_key_words(self, messages: List[MessageResponse]) -> List[str]:
        """
        メッセージから重要キーワードを抽出
        
        Args:
            messages: メッセージ一覧
        
        Returns:
            List[str]: 重要キーワードのリスト
        """
        try:
            # 簡易的なキーワード抽出（実際の実装ではNLPライブラリを使用）
            key_words = []
            
            for message in messages:
                content = message.content.lower()
                
                # 質問語の検出
                if any(word in content for word in ["何", "どう", "なぜ", "いつ", "どこ", "誰"]):
                    key_words.append("質問")
                
                # 重要度の高い単語の検出
                if any(word in content for word in ["重要", "必要", "必須", "緊急", "優先"]):
                    key_words.append("重要")
                
                # 決定事項の検出
                if any(word in content for word in ["決定", "決める", "選択", "採用", "実施"]):
                    key_words.append("決定")
            
            return list(set(key_words))  # 重複を除去
            
        except Exception as e:
            logger.error(f"キーワード抽出エラー: {str(e)}")
            return []
    
    def _has_contradictions(self, summary: str, messages: List[MessageResponse]) -> bool:
        """
        要約に矛盾がないかをチェック
        
        Args:
            summary: 要約テキスト
            messages: 元のメッセージ一覧
        
        Returns:
            bool: 矛盾がある場合はTrue
        """
        try:
            # 簡易的な矛盾チェック（実際の実装ではより詳細な分析を行う）
            summary_lower = summary.lower()
            
            # 否定語の使用チェック
            negation_words = ["ない", "ありません", "できません", "不可能"]
            has_negation = any(word in summary_lower for word in negation_words)
            
            # 元のメッセージで否定されている内容が要約で肯定されている場合のチェック
            # （簡易実装のため、詳細な矛盾検出は省略）
            
            return False  # 現在は常にFalseを返す
            
        except Exception as e:
            logger.error(f"矛盾チェックエラー: {str(e)}")
            return False
    
    async def _regenerate_summary_with_improved_prompt(
        self, 
        messages: List[MessageResponse], 
        existing_summary: Optional[str]
    ) -> str:
        """
        改善されたプロンプトで要約を再生成
        
        Args:
            messages: メッセージ一覧
            existing_summary: 既存の要約
        
        Returns:
            str: 再生成された要約
        """
        try:
            # 改善されたプロンプトを構築
            improved_prompt = f"""前回の要約が不十分でした。より詳細で正確な要約を生成してください。

会話内容:
{self._prepare_messages_for_summary(messages)}

前回の要約（不十分）:
{existing_summary or 'なし'}

改善された要約の要件:
1. 会話の具体的な内容を詳しく分析する
2. 重要なポイントを漏れなく含める
3. ユーザーの意図や目的を明確にする
4. 300文字以内で詳細にまとめる
5. 前回の要約の不足点を補完する

改善された要約:"""

            # 再生成を実行
            response = self.openai_client.chat.completions.create(
                model=settings.azure_openai_model,
                messages=[
                    {"role": "system", "content": "あなたは会話の要約を専門とするAIアシスタントです。前回の要約の不足点を分析し、より詳細で正確な要約を生成してください。"},
                    {"role": "user", "content": improved_prompt}
                ],
                max_tokens=400,
                temperature=0.2
            )
            
            improved_summary = response.choices[0].message.content
            logger.info(f"要約再生成完了: {len(improved_summary)}文字")
            
            return improved_summary
            
        except Exception as e:
            logger.error(f"要約再生成エラー: {str(e)}")
            return ""
