# FastAPI基礎実装マニュアル

## 📋 概要
このマニュアルでは、FastAPIを使用したバックエンドAPIの**絶対に必要な基本実装**について説明します。
初心者でも確実に動作するAPIを作成できるよう、必要最小限の内容に絞っています。

## �� 学習目標
- FastAPIの基本的な動作を理解する
- シンプルなAPIエンドポイントを作成できる
- 開発サーバーを起動してAPIをテストできる

## 📁 プロジェクト構造（最小構成）

backend/
├── main.py # �� 絶対必須：アプリケーションのエントリーポイント
├── requirements.txt # �� 絶対必須：依存関係
└── .env # �� 推奨：環境変数（本番環境では必須）

## 🚀 絶対必須の実装手順

### Step 1: 依存関係のインストール

```bash
# これだけは絶対に必要
pip install fastapi uvicorn
```

### Step 2: requirements.txtの作成

```txt
# 最低限必要なパッケージ
fastapi==0.104.1
uvicorn[standard]==0.24.0
```

### Step 3: 最小限のmain.py作成

```python
# main.py - これだけでも動作する最小構成
from fastapi import FastAPI

# 🟢 絶対必須：FastAPIアプリケーションの作成
app = FastAPI(
    title="シンプルAPI",
    description="最小構成のFastAPIアプリケーション",
    version="1.0.0"
)

# 🟢 絶対必須：最初のエンドポイント
@app.get("/")
async def root():
    return {"message": "Hello World"}

# 🟢 絶対必須：開発サーバー起動
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Step 4: 高度なmain.pyの作成

## 🌐 CORS設定（フロントエンド連携に必須）

### なぜCORS設定が必要？

フロントエンド（React、Vue.js等）からバックエンドAPIにアクセスする際、**ブラウザのセキュリティポリシー**により、異なるドメイン・ポート間での通信が制限されます。CORS設定がないと、フロントエンドからAPIを呼び出せません。

### 🟢 絶対必須：基本的なCORS設定

```python
from fastapi.middleware.cors import CORSMiddleware

# 🟢 絶対必須：CORSミドルウェアの追加
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React開発サーバーのデフォルトポート
    allow_credentials=True,                   # Cookie等の認証情報を許可
    allow_methods=["*"],                      # 全てのHTTPメソッドを許可
    allow_headers=["*"],                      # 全てのヘッダーを許可
)
```

### 🟡 推奨：環境別CORS設定

```python
# config.py - 環境別設定
import os

class Settings:
    # 開発環境
    if os.getenv("ENVIRONMENT") == "development":
        ALLOWED_ORIGINS = [
            "http://localhost:3000",    # React開発サーバー
            "http://localhost:8080",    # Vue.js開発サーバー
            "http://127.0.0.1:3000",   # 代替アクセス方法
        ]
    # 本番環境
    else:
        ALLOWED_ORIGINS = [
            "https://yourdomain.com",   # 本番フロントエンド
            "https://www.yourdomain.com"
        ]

settings = Settings()

# main.py - 環境別CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)
```

### 🔵 オプション：高度なCORS設定

```python
# セキュリティを重視したCORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # 必要なメソッドのみ
    allow_headers=[
        "Content-Type", 
        "Authorization", 
        "X-Requested-With"
    ],  # 必要なヘッダーのみ
    expose_headers=["X-Total-Count"],  # フロントエンドに公開するヘッダー
    max_age=3600,  # プリフライトリクエストのキャッシュ時間（秒）
)
```

## 🔄 ライフサイクル管理（アプリケーションの起動・終了処理）

### なぜライフサイクル管理が必要？

アプリケーションの起動時と終了時に、以下のような処理が必要になります：
- **起動時**: データベース接続、設定値の検証、外部サービスの初期化
- **終了時**: データベース接続の切断、リソースの解放、ログの出力

### 🟢 絶対必須：基本的なライフサイクル管理

```python
from contextlib import asynccontextmanager
import logging

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """アプリケーションのライフサイクル管理"""
    # 🟢 起動時の処理
    logger.info("🚀 アプリケーション起動中...")
    
    # 基本的な初期化処理
    logger.info("✅ 初期化完了")
    
    yield  # アプリケーション実行
    
    # 🟢 終了時の処理
    logger.info("🛑 アプリケーション終了中...")
    logger.info("✅ 終了処理完了")

# ライフサイクル管理付きのFastAPIアプリケーション
app = FastAPI(
    title="シンプルAPI",
    description="最小構成のFastAPIアプリケーション",
    version="1.0.0",
    lifespan=lifespan  # 🟢 ライフサイクル管理を追加
)
```

### 🟡 推奨：実用的なライフサイクル管理

```python
from contextlib import asynccontextmanager
import logging
from database import init_database, close_database
from config import validate_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """実用的なライフサイクル管理"""
    # 🟡 起動時の処理
    logger.info("🚀 アプリケーション起動中...")
    
    try:
        # 設定値の検証
        validate_settings()
        logger.info("✅ 設定値の検証完了")
        
        # データベース初期化
        await init_database()
        logger.info("✅ データベース接続完了")
        
        # 外部サービス接続確認
        # await check_external_services()
        logger.info("✅ 外部サービス接続確認完了")
        
    except Exception as e:
        logger.error(f"❌ 起動処理に失敗: {str(e)}")
        raise
    
    logger.info("🎉 アプリケーション起動完了")
    
    yield  # アプリケーション実行
    
    # 🟡 終了時の処理
    logger.info("🛑 アプリケーション終了中...")
    
    try:
        # データベース接続切断
        await close_database()
        logger.info("✅ データベース接続切断完了")
        
        # ログファイルのフラッシュ
        logging.shutdown()
        logger.info("✅ ログ処理完了")
        
    except Exception as e:
        logger.error(f"❌ 終了処理に失敗: {str(e)}")
    
    logger.info("👋 アプリケーション終了完了")

app = FastAPI(
    title="実用的API",
    description="ライフサイクル管理付きのFastAPIアプリケーション",
    version="1.0.0",
    lifespan=lifespan
)
```

## ⚠️ CORS設定でよくあるエラーと対処法

### エラー1: CORS policy: No 'Access-Control-Allow-Origin' header
```bash
# 原因：CORS設定が正しく設定されていない
# 解決方法：CORSミドルウェアが正しく追加されているか確認
```

### エラー2: CORS policy: The request client is not a secure context
```bash
# 原因：HTTPSからHTTPへのアクセス
# 解決方法：開発環境ではHTTP、本番環境ではHTTPSを使用
```

### エラー3: CORS policy: Credentials flag is 'true', but the 'Access-Control-Allow-Origin' header is '*'
```bash
# 原因：allow_credentials=True と allow_origins=["*"] の組み合わせ
# 解決方法：特定のオリジンを指定する
```

## ⚠️ ライフサイクル管理でよくあるエラーと対処法

### エラー1: lifespan context manager must yield exactly once
```python
# 原因：yieldが複数回呼ばれている、または呼ばれていない
# 解決方法：@asynccontextmanager内でyieldを1回だけ使用
```

### エラー2: 'NoneType' object has no attribute 'add_middleware'
```python
# 原因：app変数が正しく定義されていない
# 解決方法：FastAPI()のインスタンス化を確認
```

### Step 5: 開発サーバー起動

```bash
# 方法1: Pythonファイルから直接実行
python main.py

# 方法2: uvicornコマンドで実行（推奨）
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 🔍 動作確認

1. ブラウザで `http://localhost:8000` にアクセス
2. `{"message": "Hello World"}` が表示されれば成功！
3. `http://localhost:8000/docs` で自動生成されたAPIドキュメントを確認

## 📝 基本的なエンドポイントの追加

### GETエンドポイント（データ取得）

```python
@app.get("/users")
async def get_users():
    # 🟢 絶対必須：レスポンスを返す
    return {"users": ["Alice", "Bob", "Charlie"]}

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    # �� 絶対必須：パスパラメータの受け取り
    return {"user_id": user_id, "name": f"User{user_id}"}
```

### POSTエンドポイント（データ作成）

```python
from pydantic import BaseModel

# 🟡 推奨：リクエストデータの型定義
class UserCreate(BaseModel):
    name: str
    email: str

@app.post("/users")
async def create_user(user: UserCreate):
    # �� 絶対必須：リクエストデータの受け取り
    return {"message": f"ユーザー {user.name} を作成しました", "email": user.email}
```

## ⚠️ よくあるエラーと対処法

### エラー1: ModuleNotFoundError
```bash
# 解決方法：パッケージをインストール
pip install fastapi uvicorn
```

### エラー2: Address already in use
```bash
# 解決方法：ポート番号を変更
uvicorn main:app --port 8001
```

### エラー3: ImportError
```python
# 解決方法：ファイル名とインポート名を一致させる
# ファイル名: main.py → import main
```

## �� 次のステップ

基本的なAPIが動作するようになったら、以下を学習してください：

1. **�� 推奨**: [API設計・実装ガイドライン](./API設計・実装ガイドライン.md) - より良いAPI設計
2. **�� 推奨**: [データベース連携実装マニュアル](./データベース連携実装マニュアル.md) - データの永続化
3. **🔵 オプション**: [認証・セキュリティ実装マニュアル](./認証・セキュリティ実装マニュアル.md) - セキュリティ強化

## �� 実践のコツ

- **最初はシンプルに**: 複雑な機能は後から追加
- **エラーは友達**: エラーメッセージをよく読む
- **小さく始める**: 1つのエンドポイントが動作してから次の機能を追加

## �� 参考資料

- [FastAPI公式ドキュメント](https://fastapi.tiangolo.com/) - 詳細な情報
- [Uvicorn公式ドキュメント](https://www.uvicorn.org/) - サーバー設定
