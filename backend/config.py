"""
アプリケーション設定管理
環境変数とアプリケーション設定を一元管理
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """アプリケーション設定クラス"""
    
    # Azure OpenAI設定
    azure_openai_api_key: str
    azure_openai_endpoint: str
    azure_openai_model: str = "gpt-4o"
    
    # Azure CosmosDB設定
    azure_cosmosdb_endpoint: str
    azure_cosmosdb_account_key: str
    azure_cosmosdb_database: str = "chatbot_db"
    
    # アプリケーション設定
    app_env: str = "development"
    debug: bool = True
    summary_interval: int = 10  # 10回ごとに要約
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# 設定インスタンスの作成
settings = Settings()

def validate_settings():
    """設定値の検証"""
    required_settings = [
        ("AZURE_OPENAI_API_KEY", settings.azure_openai_api_key),
        ("AZURE_OPENAI_ENDPOINT", settings.azure_openai_endpoint),
        ("AZURE_COSMOSDB_ENDPOINT", settings.azure_cosmosdb_endpoint),
        ("AZURE_COSMOSDB_ACCOUNT_KEY", settings.azure_cosmosdb_account_key),
    ]
    
    missing_settings = []
    for name, value in required_settings:
        if not value:
            missing_settings.append(name)
    
    if missing_settings:
        raise ValueError(f"以下の環境変数が設定されていません: {', '.join(missing_settings)}")
    
    return True
