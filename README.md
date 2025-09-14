# 生成AIチャットボットアプリケーション

Azure OpenAIとAzure CosmosDBを使用したシンプルなチャットボットアプリケーションです。

## 機能

- 🤖 Azure OpenAI (gpt-4o)を使用したAIチャット
- 💬 会話履歴の管理
- 📝 自動要約機能（10回ごと）
- 🎯 左ペインでの会話履歴表示（タイトルのみ）
- 🔄 過去の会話の再開
- 🔑 セッションベースのユーザー管理（UUID発行）

## 技術スタック

### フロントエンド
- React 18.x (Python 3.12と対応する最近のバージョン)
- TypeScript
- CSS Modules

### バックエンド
- Python 3.12
- FastAPI
- Azure OpenAI SDK
- Azure CosmosDB SDK

## セットアップ

### 前提条件
- Node.js 18+ (Python 3.12と対応するReactバージョン)
- Python 3.12
- Azure アカウント
- Azure OpenAI リソース
- Azure CosmosDB リソース

### 環境変数の設定
`.env`ファイルを作成し、以下の環境変数を設定してください：

```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_MODEL=gpt-4o

# Azure CosmosDB
AZURE_COSMOSDB_CONNECTION_STRING=your_connection_string
AZURE_COSMOSDB_DATABASE=your_database_name
```

### フロントエンドのセットアップ
```bash
cd frontend
npm install
npm start
```

### バックエンドのセットアップ
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## プロジェクト構造

```
BFT/
├── frontend/          # React フロントエンド
├── backend/           # Python バックエンド
├── docs/             # ドキュメント
│   ├── 要件まとめ.md
│   ├── 仕様書.md
│   └── DB設計書.md
└── README.md
```

## 開発

詳細な仕様については以下のドキュメントを参照してください：

- [要件まとめ](./docs/要件まとめ.md)
- [仕様書](./docs/仕様書.md)
- [DB設計書](./docs/DB設計書.md)

## 要約機能の品質基準

会話の要約は以下の基準に基づいて生成されます：

- 会話の簡潔な総括
- 重要な事実
- 決定事項
- 未解決タスク
- その他必要と考えられる内容

## 設計方針

- **必要最低限の機能のみ実装**：複雑化を避け、シンプルなアプリケーションを目指す
- **直近10回の会話履歴は完全保持**：AI応答生成時の文脈として使用
- **10回ごとの要約処理**：効率的なストレージ管理
- **要約の品質管理**：重要情報の欠落防止
- **アカウント管理はスコープ外**：セッション開始時にUUIDを発行して`user_id`として扱う

## セッション管理

- アカウント管理機能は実装しない
- セッション開始時にUUIDを1つ発行
- 発行されたUUIDを`user_id`として使用
- セッション期間中は同一の`user_id`で会話を管理
- ブラウザのローカルストレージまたはセッションストレージで`user_id`を保持

## ライセンス

MIT License
