# 生成AIチャットボット - バックエンド

## 概要

Azure OpenAIとAzure CosmosDBを使用したチャットボットアプリケーションのバックエンドAPIです。
FastAPIで構築されており、リアルタイムチャット、会話管理、自動要約などの機能を提供します。

## 機能

- **チャット機能**: Azure OpenAIを使用したAI応答生成
- **会話管理**: 会話の作成、取得、更新
- **自動要約**: 10回ごとの会話要約生成
- **データ永続化**: Azure CosmosDBでのデータ保存
- **RESTful API**: フロントエンドとの連携用API

## 技術スタック

- **フレームワーク**: FastAPI
- **データベース**: Azure CosmosDB
- **AIサービス**: Azure OpenAI
- **言語**: Python 3.8+
- **非同期処理**: asyncio

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

`.env`ファイルを作成し、以下の環境変数を設定してください：

```bash
# Azure OpenAI設定
AZURE_OPENAI_API_KEY=your_azure_openai_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_MODEL=gpt-4o

# Azure CosmosDB設定
AZURE_COSMOSDB_ENDPOINT=https://your-account.documents.azure.com:443/
AZURE_COSMOSDB_ACCOUNT_KEY=your_account_key_here
AZURE_COSMOSDB_DATABASE=chatbot_db

# アプリケーション設定
APP_ENV=development
DEBUG=true
SUMMARY_INTERVAL=10
```

### 3. アプリケーションの起動

```bash
# 開発モードで起動
python main.py

# または、uvicornで直接起動
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API エンドポイント

### ヘルスチェック

- `GET /` - アプリケーション情報
- `GET /health` - ヘルスチェック

### チャット機能

- `POST /api/chat` - チャットメッセージの送信とAI応答生成

### 会話管理

- `POST /api/conversations` - 新しい会話の作成
- `GET /api/conversations` - ユーザーの会話履歴取得
- `GET /api/conversations/{conversation_id}` - 会話詳細とメッセージ取得
- `DELETE /api/conversations/{conversation_id}` - 会話の削除（現在は未実装）

## データベース設計

### コンテナー構成

- **conversations**: 会話情報の保存
  - パーティションキー: `user_id`
- **messages**: メッセージの保存
  - パーティションキー: `conversation_id`

### データモデル

詳細なデータモデルは `models.py` を参照してください。

## 開発

### プロジェクト構造

```
backend/
├── main.py              # FastAPIアプリケーション
├── config.py            # 設定管理
├── database.py          # データベース接続
├── models.py            # データモデル定義
├── services/            # ビジネスロジック
│   ├── chat_service.py      # チャット機能
│   ├── conversation_service.py # 会話管理
│   └── summary_service.py    # 要約生成
└── requirements.txt     # 依存関係
```

### ログ設定

ログレベルは `main.py` で設定されています。開発時は `INFO` レベルで動作します。

### エラーハンドリング

各APIエンドポイントで適切なエラーハンドリングが実装されており、HTTPステータスコードとエラーメッセージを返します。

## 設定

### 要約間隔

`SUMMARY_INTERVAL` 環境変数で、何回のメッセージごとに要約を生成するかを設定できます。デフォルトは10回です。

### Azure OpenAI設定

- `AZURE_OPENAI_MODEL`: 使用するモデル名（デフォルト: gpt-4o）
- `AZURE_OPENAI_API_VERSION`: APIバージョン（固定: 2024-10-21）

## トラブルシューティング

### よくある問題

1. **環境変数が設定されていない**
   - エラー: "設定値の検証に失敗"
   - 解決: `.env`ファイルの環境変数を確認

2. **Azure CosmosDB接続エラー**
   - エラー: "データベース初期化エラー"
   - 解決: エンドポイントとアカウントキーを確認

3. **Azure OpenAI APIエラー**
   - エラー: "AI応答生成エラー"
   - 解決: APIキーとエンドポイントを確認

### ログの確認

アプリケーション起動時と各API呼び出し時にログが出力されます。エラーが発生した場合は、ログを確認して原因を特定してください。

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。
