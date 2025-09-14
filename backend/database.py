"""
データベース接続管理
Azure CosmosDBとの接続とコンテナーの初期化
"""

import asyncio
import logging
from typing import Optional
from azure.cosmos import CosmosClient, PartitionKey
from azure.cosmos.exceptions import CosmosHttpResponseError, CosmosResourceNotFoundError

from config import settings

logger = logging.getLogger(__name__)

# グローバル変数
cosmos_client: Optional[CosmosClient] = None
database = None
conversations_container = None
messages_container = None

async def init_database():
    """データベースとコンテナーの初期化"""
    global cosmos_client, database, conversations_container, messages_container
    
    try:
        # CosmosDBクライアントの作成（個別の環境変数を使用）
        cosmos_client = CosmosClient(
            url=settings.azure_cosmosdb_endpoint,
            credential=settings.azure_cosmosdb_account_key
        )
        
        # データベースの取得または作成
        database = cosmos_client.get_database_client(settings.azure_cosmosdb_database)
        try:
            database.read()
            logger.info(f"データベース '{settings.azure_cosmosdb_database}' に接続しました")
        except CosmosHttpResponseError:
            # データベースが存在しない場合は作成
            database = cosmos_client.create_database(settings.azure_cosmosdb_database)
            logger.info(f"データベース '{settings.azure_cosmosdb_database}' を作成しました")
        
        # conversationsコンテナーの取得または作成
        try:
            conversations_container = database.get_container_client("conversations")
            conversations_container.read()
            logger.info("conversationsコンテナーに接続しました")
            
            # 既存データの確認
            try:
                sample_query = "SELECT TOP 1 * FROM c"
                sample_results = list(conversations_container.query_items(
                    query=sample_query,
                    enable_cross_partition_query=True
                ))
                if sample_results:
                    logger.info(f"既存データの構造: {list(sample_results[0].keys())}")
                    logger.info(f"サンプルデータ: {sample_results[0]}")
                else:
                    logger.info("conversationsコンテナーにデータがありません")
            except Exception as e:
                logger.warning(f"既存データの確認に失敗: {str(e)}")
                
        except (CosmosHttpResponseError, CosmosResourceNotFoundError):
            # コンテナーが存在しない場合は作成（serverless対応）
            try:
                conversations_container = database.create_container(
                    id="conversations",
                    partition_key=PartitionKey(path="/user_id")
                    # serverlessアカウントではoffer_throughputを指定しない
                )
                logger.info("conversationsコンテナーを作成しました")
            except Exception as e:
                logger.error(f"conversationsコンテナーの作成に失敗: {str(e)}")
                raise
        
        # messagesコンテナーの取得または作成
        try:
            messages_container = database.get_container_client("messages")
            messages_container.read()
            logger.info("messagesコンテナーに接続しました")
        except (CosmosHttpResponseError, CosmosResourceNotFoundError):
            # コンテナーが存在しない場合は作成（serverless対応）
            try:
                messages_container = database.create_container(
                    id="messages",
                    partition_key=PartitionKey(path="/conversation_id")
                    # serverlessアカウントではoffer_throughputを指定しない
                )
                logger.info("messagesコンテナーを作成しました")
            except Exception as e:
                logger.error(f"messagesコンテナーの作成に失敗: {str(e)}")
                raise
        
        logger.info("データベース初期化が完了しました")
        
    except Exception as e:
        logger.error(f"データベース初期化エラー: {str(e)}")
        raise

def get_conversations_container():
    """conversationsコンテナーの取得"""
    if conversations_container is None:
        raise RuntimeError("データベースが初期化されていません")
    return conversations_container

def get_messages_container():
    """messagesコンテナーの取得"""
    if messages_container is None:
        raise RuntimeError("データベースが初期化されていません")
    return messages_container

def get_database():
    """データベースの取得"""
    if database is None:
        raise RuntimeError("データベースが初期化されていません")
    return database

async def close_database():
    """データベース接続のクローズ"""
    global cosmos_client
    if cosmos_client:
        cosmos_client.close()
        logger.info("データベース接続をクローズしました")
