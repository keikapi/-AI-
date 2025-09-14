# API設計・実装ガイドライン

## 📋 概要
このガイドラインでは、**実用的で保守性の高いAPI**を作成するための設計原則と実装パターンについて説明します。
基本的なAPIが動作するようになった後に学習してください。

## �� 学習目標
- RESTful APIの設計原則を理解する
- 適切なHTTPステータスコードを使用する
- エラーハンドリングを適切に実装する
- パフォーマンスを考慮したAPI設計ができる

## �� 絶対必須の設計原則

### 1. 一貫性のある命名規則

```python
# 🟢 良い例：統一された命名規則
GET    /api/users              # ユーザー一覧
POST   /api/users              # ユーザー作成
GET    /api/users/{id}         # 特定ユーザー
PUT    /api/users/{id}         # ユーザー更新
DELETE /api/users/{id}         # ユーザー削除

# ❌ 悪い例：バラバラな命名
GET    /api/getUsers
POST   /api/createUser
POST   /api/updateUser
POST   /api/deleteUser
```

### 2. 適切なHTTPステータスコード

```python
from fastapi import HTTPException

# 🟢 絶対必須：適切なステータスコード
@app.get("/api/users/{id}")
async def get_user(id: str):
    user = await user_service.get_user(id)
    if not user:
        # 🟢 404: リソースが見つからない
        raise HTTPException(status_code=404, detail="ユーザーが見つかりません")
    return user

@app.post("/api/users")
async def create_user(user_data: UserCreate):
    try:
        user = await user_service.create_user(user_data)
        # 🟢 201: 作成成功
        return user, 201
    except ValueError as e:
        # 🟢 400: 無効なリクエスト
        raise HTTPException(status_code=400, detail=str(e))
```

## 🟡 推奨の設計パターン

### 1. ページネーション対応

**ページネーションとは？**
大量のデータを一度に表示するのではなく、**ページに分けて表示する仕組み**です。例えば、1000人のユーザーがいる場合、一度に全員を表示せず、20人ずつページを分けて表示します。

**なぜ必要？**
- **パフォーマンス向上**: 大量データの読み込み時間を短縮
- **ユーザビリティ**: 見やすく、操作しやすい
- **サーバー負荷軽減**: メモリ使用量を抑制

**実装例**
```python
@app.get("/api/users")
async def get_users(
    # 🟡 推奨：ページネーションパラメータ
    page: int = Query(1, ge=1, description="ページ番号（1から開始）"),
    per_page: int = Query(20, ge=1, le=100, description="1ページあたりの件数（最大100件）")
):
    # ページ番号からデータベースのオフセットを計算
    # 例: ページ2、20件/ページ → オフセット20（21番目から取得）
    offset = (page - 1) * per_page
    
    # データベースから指定範囲のユーザーを取得
    users, total = await user_service.get_users_paginated(offset, per_page)
    
    # レスポンスに便利な情報を含める
    return {
        "users": users,
        "pagination": {
            "page": page,              # 現在のページ番号
            "per_page": per_page,      # 1ページあたりの件数
            "total": total,            # 全体の件数
            "total_pages": (total + per_page - 1) // per_page,  # 全ページ数
            "has_next": offset + per_page < total,  # 次のページがあるか
            "has_prev": page > 1       # 前のページがあるか
        }
    }
```

**使用例**
```bash
# 1ページ目（1-20件目）を取得
GET /api/users?page=1&per_page=20

# 3ページ目（41-60件目）を取得
GET /api/users?page=3&per_page=20
```

### 2. 検索・フィルタリング

**検索・フィルタリングとは？**
ユーザーが**特定の条件に合致するデータだけを取得**できる機能です。例えば、「名前に'田中'を含むユーザー」や「アクティブなユーザーのみ」といった絞り込みができます。

**なぜ必要？**
- **使いやすさ**: 必要な情報を素早く見つけられる
- **効率性**: 不要なデータの取得を避けられる
- **実用性**: 実際のアプリケーションでは必須の機能

**実装例**
```python
from typing import Optional

@app.get("/api/users")
async def get_users(
    # 🟡 推奨：検索・フィルタリングパラメータ
    search: Optional[str] = Query(None, description="名前やメールで検索"),
    is_active: Optional[bool] = Query(None, description="アクティブ状態で絞り込み"),
    age_min: Optional[int] = Query(None, ge=0, description="最小年齢"),
    age_max: Optional[int] = Query(None, le=150, description="最大年齢")
):
    # フィルター条件を辞書にまとめる
    filters = {}
    
    # 検索キーワードが指定されている場合
    if search:
        filters["search"] = search
    
    # アクティブ状態が指定されている場合（True/False/未指定）
    if is_active is not None:
        filters["is_active"] = is_active
    
    # 年齢範囲が指定されている場合
    if age_min is not None:
        filters["age_min"] = age_min
    if age_max is not None:
        filters["age_max"] = age_max
    
    # サービス層でフィルター条件を適用してデータ取得
    users = await user_service.get_users_with_filters(filters)
    
    return {
        "users": users,
        "filters_applied": filters,  # 適用されたフィルター条件を返す
        "count": len(users)          # 結果件数
    }
```

**使用例**
```bash
# 全ユーザーを取得
GET /api/users

# 名前に「田中」を含むユーザーを検索
GET /api/users?search=田中

# アクティブなユーザーのみを取得
GET /api/users?is_active=true

# 20-30歳のアクティブユーザーを検索
GET /api/users?is_active=true&age_min=20&age_max=30

# 複数条件の組み合わせ
GET /api/users?search=田中&is_active=true&age_min=25
```

## �� オプションの高度な機能

### 1. レスポンスキャッシュ

**レスポンスキャッシュとは？**
一度取得したデータを**一定時間メモリに保存**して、同じリクエストが来た際に素早く結果を返す仕組みです。データベースへの負荷を軽減し、レスポンス速度を向上させます。

**いつ使う？**
- **頻繁にアクセスされるデータ**: ユーザープロフィール、設定情報など
- **変更が少ないデータ**: カテゴリ一覧、地域情報など
- **計算が重いデータ**: 統計情報、レポートデータなど

**注意点**
- **リアルタイム性が重要なデータには使用しない**（在庫情報、残高情報など）
- **適切なキャッシュ時間を設定**（長すぎると古いデータ、短すぎると効果なし）

**実装例**
```python
from fastapi_cache import FastAPICache
from fastapi_cache.decorator import cache

@app.get("/api/users/{id}")
@cache(expire=300)  # 🔵 オプション：5分間（300秒）キャッシュ
async def get_user(id: str):
    """
    ユーザー情報を取得（キャッシュ付き）
    初回はデータベースから取得、5分間は同じデータを返す
    """
    return await user_service.get_user(id)

@app.get("/api/categories")
@cache(expire=3600)  # 1時間キャッシュ（変更頻度が低いデータ）
async def get_categories():
    """
    カテゴリ一覧を取得（長時間キャッシュ）
    """
    return await category_service.get_all_categories()

@app.get("/api/stats/daily")
@cache(expire=900)  # 15分キャッシュ（計算が重いデータ）
async def get_daily_stats():
    """
    日次統計を取得（計算処理が重いため中時間キャッシュ）
    """
    return await stats_service.calculate_daily_stats()
```

**効果の例**
```bash
# 1回目のリクエスト（データベースから取得：500ms）
GET /api/users/123
→ レスポンス時間: 500ms

# 2回目のリクエスト（キャッシュから取得：10ms）
GET /api/users/123
→ レスポンス時間: 10ms（50倍高速！）
```

### 2. レート制限

**レート制限とは？**
**一定時間内のリクエスト数を制限**してサーバーを保護する仕組みです。例えば「1分間に10回まで」といった制限を設けることで、サーバーの過負荷や悪意のあるアクセスを防ぎます。

**なぜ必要？**
- **サーバー保護**: 大量のリクエストによるサーバーダウンを防ぐ
- **公平性**: 特定ユーザーがリソースを独占することを防ぐ
- **セキュリティ**: 悪意のある攻撃（DDoS、ブルートフォース）を防ぐ
- **コスト削減**: 無駄なリソース消費を抑制

**どんな場面で使う？**
- **ログイン機能**: パスワード総当たり攻撃を防ぐ
- **データ取得API**: 大量データの連続取得を制限
- **投稿機能**: スパム投稿を防ぐ
- **外部API呼び出し**: 外部サービスの利用制限に対応

**実装例**
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from fastapi import Request

# レート制限の設定（IPアドレスベース）
limiter = Limiter(key_func=get_remote_address)

@app.get("/api/users")
@limiter.limit("10/minute")  # 🔵 1分間に10回まで
async def get_users(request: Request):
    """
    ユーザー一覧取得（レート制限付き）
    同一IPから1分間に10回を超えるリクエストは拒否
    """
    return await user_service.get_users()

@app.post("/api/login")
@limiter.limit("5/minute")  # ログインは厳しく制限
async def login(request: Request, credentials: LoginCredentials):
    """
    ログイン（厳しいレート制限）
    パスワード総当たり攻撃を防ぐため1分間に5回まで
    """
    return await auth_service.login(credentials)

@app.post("/api/posts")
@limiter.limit("20/hour")  # 投稿は1時間単位で制限
async def create_post(request: Request, post_data: PostCreate):
    """
    投稿作成（時間単位の制限）
    スパム投稿を防ぐため1時間に20投稿まで
    """
    return await post_service.create_post(post_data)
```

**制限に引っかかった場合のレスポンス**
```json
{
    "error": "Rate limit exceeded",
    "detail": "1 per 1 minute",
    "retry_after": 45
}
```

**制限時間の設定例**
```python
# 様々な制限パターン
@limiter.limit("1/second")     # 1秒に1回
@limiter.limit("60/minute")    # 1分に60回
@limiter.limit("1000/hour")    # 1時間に1000回
@limiter.limit("10000/day")    # 1日に10000回
```

## �� 実装チェックリスト

### 🟢 絶対必須（最低限）
- [ ] エンドポイントの命名規則が統一されている
- [ ] 適切なHTTPステータスコードを使用している
- [ ] 基本的なエラーハンドリングが実装されている
- [ ] レスポンス形式が統一されている

### �� 推奨（実用的なAPI）
- [ ] ページネーションが実装されている
- [ ] 検索・フィルタリング機能がある
- [ ] リクエスト・レスポンスのバリデーションがある
- [ ] ログ出力が適切に実装されている

### �� オプション（本格的なAPI）
- [ ] キャッシュ機能が実装されている
- [ ] レート制限が設定されている
- [ ] APIバージョニングが実装されている
- [ ] 監視・メトリクスが設定されている

## 🚀 実装例：完全なユーザーAPI

**この実装例の特徴**
- ✅ **一貫した命名規則**: RESTfulなエンドポイント設計
- ✅ **適切なステータスコード**: 201(作成), 404(見つからない), 500(エラー)
- ✅ **型安全性**: Pydanticによるリクエスト・レスポンス検証
- ✅ **ページネーション**: 大量データに対応
- ✅ **エラーハンドリング**: わかりやすいエラーメッセージ
- ✅ **ログ出力**: デバッグと運用に必要な情報

```python
from fastapi import FastAPI, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from typing import Optional, List
import logging

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ユーザー管理API", version="1.0.0")

# 🟢 データモデル（Pydantic）- リクエスト・レスポンスの型定義
class UserCreate(BaseModel):
    """ユーザー作成時のリクエストデータ"""
    username: str = Field(..., min_length=3, max_length=50, description="ユーザー名（3-50文字）")
    email: str = Field(..., regex=r"^[^@]+@[^@]+\.[^@]+$", description="メールアドレス")
    full_name: Optional[str] = Field(None, max_length=100, description="フルネーム（任意）")

class UserResponse(BaseModel):
    """ユーザー情報のレスポンスデータ"""
    id: str
    username: str
    email: str
    full_name: Optional[str]
    created_at: str
    
    class Config:
        # ORMモデルからPydanticモデルへの変換を有効化
        from_attributes = True

# 🟡 ユーザー管理サービス（ビジネスロジック）
class UserService:
    """ユーザー関連のビジネスロジックを担当"""
    
    def __init__(self):
        # 実際の実装ではデータベースを使用
        self.users = {}
        self.counter = 1
    
    async def create_user(self, user_data: UserCreate):
        """新しいユーザーを作成"""
        # 実際の実装では重複チェックやパスワードハッシュ化を行う
        user_id = str(self.counter)
        user = {
            "id": user_id,
            "username": user_data.username,
            "email": user_data.email,
            "full_name": user_data.full_name,
            "created_at": "2024-01-01T00:00:00Z"
        }
        self.users[user_id] = user
        self.counter += 1
        return user
    
    async def get_users(self, skip: int = 0, limit: int = 100):
        """ユーザー一覧を取得（ページネーション対応）"""
        user_list = list(self.users.values())
        return user_list[skip:skip + limit], len(user_list)
    
    async def get_user(self, user_id: str):
        """特定のユーザーを取得"""
        return self.users.get(user_id)

# サービスインスタンス作成
user_service = UserService()

# 🟢 APIエンドポイント
@app.post("/api/users", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate):
    """
    ユーザー作成エンドポイント
    
    - **POST** メソッドでデータ作成
    - **201** ステータスコードで作成成功を表現
    - **response_model** でレスポンス形式を指定
    """
    try:
        user = await user_service.create_user(user_data)
        logger.info(f"ユーザー作成成功: {user['username']}")
        return user
    except Exception as e:
        logger.error(f"ユーザー作成エラー: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="ユーザー作成中にエラーが発生しました"
        )

@app.get("/api/users", response_model=List[UserResponse])
async def get_users(
    page: int = Query(1, ge=1, description="ページ番号（1から開始）"),
    per_page: int = Query(20, ge=1, le=100, description="1ページあたりの件数（最大100）")
):
    """
    ユーザー一覧取得エンドポイント
    
    - **ページネーション対応**: 大量データでも高速
    - **Query パラメータ**: URLクエリでページ指定
    - **バリデーション**: ge(以上), le(以下)で範囲制限
    """
    skip = (page - 1) * per_page
    users, total = await user_service.get_users(skip, per_page)
    
    logger.info(f"ユーザー一覧取得: ページ{page}, {len(users)}件")
    return users

@app.get("/api/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """
    特定ユーザー取得エンドポイント
    
    - **パスパラメータ**: URLパスに含まれるユーザーID
    - **404エラー**: 存在しないユーザーへの適切な対応
    """
    user = await user_service.get_user(user_id)
    if not user:
        logger.warning(f"ユーザーが見つかりません: {user_id}")
        raise HTTPException(
            status_code=404, 
            detail="ユーザーが見つかりません"
        )
    
    logger.info(f"ユーザー取得成功: {user['username']}")
    return user

# 🟢 アプリケーション起動
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**このAPIの使用例**
```bash
# ユーザー作成
curl -X POST "http://localhost:8000/api/users" \
     -H "Content-Type: application/json" \
     -d '{"username": "tanaka", "email": "tanaka@example.com", "full_name": "田中太郎"}'

# ユーザー一覧取得（1ページ目、20件）
curl "http://localhost:8000/api/users?page=1&per_page=20"

# 特定ユーザー取得
curl "http://localhost:8000/api/users/1"

# APIドキュメント確認
# ブラウザで http://localhost:8000/docs にアクセス
```

## �� 実践のコツ

1. **段階的に実装**: 基本機能 → 推奨機能 → オプション機能の順で実装
2. **エラーハンドリング**: ユーザーにとって分かりやすいエラーメッセージを返す
3. **ログ出力**: デバッグと運用に必要な情報を適切にログ出力
4. **テスト**: 各機能を実装したら必ずテストする

## �� 次のステップ

1. **�� 推奨**: [データベース連携実装マニュアル](./データベース連携実装マニュアル.md) - データの永続化
2. **🔵 オプション**: [認証・セキュリティ実装マニュアル](./認証・セキュリティ実装マニュアル.md) - セキュリティ強化
3. **�� オプション**: [テスト・デプロイメントマニュアル](./テスト・デプロイメントマニュアル.md) - 本格運用

## 🔗 参考資料

- [RESTful API設計ガイド](https://restfulapi.net/)
- [HTTPステータスコード一覧](https://developer.mozilla.org/ja/docs/Web/HTTP/Status)
- [FastAPI公式ドキュメント](https://fastapi.tiangolo.com/)