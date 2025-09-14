# React API通信実装マニュアル

## 📋 概要
このマニュアルでは、ReactアプリケーションでバックエンドAPIと通信するための**axios**を使用した実装方法について説明します。Reactの知識があまりない方でも理解できるよう、基本概念から段階的に解説します。

## 🎯 学習目標
- ReactアプリケーションでAPI通信を行う基本的な仕組みを理解する
- axiosを使用したHTTPリクエストの実装方法を習得する
- エラーハンドリングとローディング状態の管理を実装できる
- 実用的なAPI通信機能を持つReactコンポーネントを作成できる

## 🔍 基本概念の理解

### **Reactとは？**
Reactは、**ユーザーインターフェース（UI）を構築するためのJavaScriptライブラリ**です。Webページの見た目と動作を管理します。

### **API通信とは？**
- **API**: アプリケーションプログラミングインターフェース
- **通信**: フロントエンド（React）とバックエンド（サーバー）の間でデータをやり取りすること

### **なぜAPI通信が必要？**
```
ユーザーがボタンをクリック
    ↓
ReactがAPIにリクエストを送信
    ↓
サーバーがデータを処理
    ↓
Reactがレスポンスを受信して画面を更新
```

## 📁 プロジェクト構造（最小構成）

```
frontend/
├── src/
│   ├── services/
│   │   └── api.ts          # 🟢 絶対必須：API通信の中心
│   ├── types/
│   │   └── index.ts        # 🟡 推奨：データの型定義
│   ├── components/
│   │   └── ApiExample.tsx  # 🟢 絶対必須：APIを使用するコンポーネント
│   └── App.tsx             # 🟢 絶対必須：メインアプリケーション
├── package.json             # 🟢 絶対必須：依存関係
└── .env                     # 🟡 推奨：環境変数
```

## 🚀 絶対必須の実装手順

### Step 1: 依存関係のインストール

```bash
# これだけは絶対に必要
npm install axios

# 型定義も一緒にインストール（TypeScript使用時）
npm install @types/axios
```

### Step 2: 基本的なAPIクライアント作成

```typescript
// src/services/api.ts - 最小構成
import axios from 'axios';

// 🟢 絶対必須：APIの基本URL設定
const API_BASE_URL = 'http://localhost:8000';

// 🟢 絶対必須：axiosインスタンスの作成
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,  // 10秒でタイムアウト
});

// 🟢 絶対必須：基本的なGETリクエスト
export const getData = async () => {
  try {
    const response = await apiClient.get('/api/data');
    return response.data;
  } catch (error) {
    console.error('エラーが発生しました:', error);
    throw error;
  }
};

// 🟢 絶対必須：基本的なPOSTリクエスト
export const postData = async (data: any) => {
  try {
    const response = await apiClient.post('/api/data', data);
    return response.data;
  } catch (error) {
    console.error('エラーが発生しました:', error);
    throw error;
  }
};
```

### Step 3: 基本的なReactコンポーネント作成

```typescript
// src/components/ApiExample.tsx - 最小構成
import React, { useState, useEffect } from 'react';
import { getData, postData } from '../services/api';

const ApiExample: React.FC = () => {
  // 🟢 絶対必須：状態管理
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 🟢 絶対必須：データ取得処理
  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const result = await getData();
      setData(result);
      
    } catch (error) {
      setError('データの取得に失敗しました');
    } finally {
      setLoading(false);
    }
  };

  // 🟢 絶対必須：データ送信処理
  const handleSubmit = async (formData: any) => {
    try {
      setLoading(true);
      setError(null);
      
      const result = await postData(formData);
      console.log('送信成功:', result);
      
      // 成功後にデータを再取得
      fetchData();
      
    } catch (error) {
      setError('データの送信に失敗しました');
    } finally {
      setLoading(false);
    }
  };

  // 🟢 絶対必須：コンポーネント表示時の処理
  useEffect(() => {
    fetchData();
  }, []);

  // 🟢 絶対必須：ローディング状態の表示
  if (loading) {
    return <div>読み込み中...</div>;
  }

  // 🟢 絶対必須：エラー状態の表示
  if (error) {
    return <div>エラー: {error}</div>;
  }

  // 🟢 絶対必須：データの表示
  return (
    <div>
      <h2>API通信の例</h2>
      {data && (
        <div>
          <h3>取得したデータ:</h3>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
      
      <button onClick={fetchData}>
        データを再取得
      </button>
    </div>
  );
};

export default ApiExample;
```

### Step 4: アプリケーションに組み込み

```typescript
// src/App.tsx - メインアプリケーション
import React from 'react';
import ApiExample from './components/ApiExample';

function App() {
  return (
    <div className="App">
      <h1>React API通信アプリ</h1>
      <ApiExample />
    </div>
  );
}

export default App;
```

## 🌐 環境別設定（推奨）

### 1. 環境変数ファイルの作成

```bash
# .env.development（開発環境）
REACT_APP_API_BASE_URL=http://localhost:8000

# .env.production（本番環境）
REACT_APP_API_BASE_URL=https://api.yourdomain.com
```

### 2. 環境別設定の実装

```typescript
// src/services/api.ts - 環境別設定
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

console.log('API Base URL:', API_BASE_URL); // 設定確認用

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});
```

## 🟡 推奨の実装パターン

### 1. エラーハンドリングの改善

```typescript
// src/services/api.ts - 改善されたエラーハンドリング
import axios, { AxiosError } from 'axios';

// 🟡 推奨：エラーメッセージの統一管理
export const getErrorMessage = (error: any): string => {
  if (axios.isAxiosError(error)) {
    // サーバーからのエラーメッセージ
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    }
    
    // HTTPステータスコード別のメッセージ
    switch (error.response?.status) {
      case 400:
        return 'リクエストが正しくありません';
      case 401:
        return '認証が必要です';
      case 403:
        return 'アクセスが拒否されました';
      case 404:
        return 'リソースが見つかりません';
      case 500:
        return 'サーバーエラーが発生しました';
      default:
        return 'ネットワークエラーが発生しました';
    }
  }
  
  return '予期しないエラーが発生しました';
};

// 🟡 推奨：改善されたAPI関数
export const getData = async () => {
  try {
    const response = await apiClient.get('/api/data');
    return response.data;
  } catch (error) {
    const message = getErrorMessage(error);
    throw new Error(message);
  }
};
```

### 2. ローディング状態の詳細管理

```typescript
// src/components/ApiExample.tsx - 詳細なローディング状態
const ApiExample: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // 🟡 推奨：個別のローディング状態
  const [fetchLoading, setFetchLoading] = useState(false);
  const [submitLoading, setSubmitLoading] = useState(false);

  const fetchData = async () => {
    try {
      setFetchLoading(true);
      setError(null);
      
      const result = await getData();
      setData(result);
      
    } catch (error) {
      setError(error instanceof Error ? error.message : 'データの取得に失敗しました');
    } finally {
      setFetchLoading(false);
    }
  };

  const handleSubmit = async (formData: any) => {
    try {
      setSubmitLoading(true);
      setError(null);
      
      const result = await postData(formData);
      console.log('送信成功:', result);
      fetchData(); // データを再取得
      
    } catch (error) {
      setError(error instanceof Error ? error.message : 'データの送信に失敗しました');
    } finally {
      setSubmitLoading(false);
    }
  };

  return (
    <div>
      <h2>API通信の例</h2>
      
      {/* データ表示 */}
      {data && (
        <div>
          <h3>取得したデータ:</h3>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
      
      {/* 個別のローディング表示 */}
      <button 
        onClick={fetchData} 
        disabled={fetchLoading}
      >
        {fetchLoading ? '取得中...' : 'データを再取得'}
      </button>
      
      <button 
        onClick={() => handleSubmit({ test: 'data' })} 
        disabled={submitLoading}
      >
        {submitLoading ? '送信中...' : 'テストデータ送信'}
      </button>
      
      {/* エラー表示 */}
      {error && (
        <div style={{ color: 'red', marginTop: '10px' }}>
          エラー: {error}
        </div>
      )}
    </div>
  );
};
```

### 3. 型安全性の向上（TypeScript使用時）

```typescript
// src/types/index.ts - データ型の定義
export interface User {
  id: string;
  name: string;
  email: string;
  created_at: string;
}

export interface CreateUserRequest {
  name: string;
  email: string;
}

export interface ApiResponse<T> {
  data: T;
  message?: string;
  success: boolean;
}

// src/services/api.ts - 型安全なAPI関数
export const getUsers = async (): Promise<User[]> => {
  try {
    const response = await apiClient.get<ApiResponse<User[]>>('/api/users');
    return response.data.data;
  } catch (error) {
    const message = getErrorMessage(error);
    throw new Error(message);
  }
};

export const createUser = async (userData: CreateUserRequest): Promise<User> => {
  try {
    const response = await apiClient.post<ApiResponse<User>>('/api/users', userData);
    return response.data.data;
  } catch (error) {
    const message = getErrorMessage(error);
    throw new Error(message);
  }
};
```

## 🔵 オプションの高度な機能

### 1. リクエスト・レスポンスインターセプター

```typescript
// src/services/api.ts - インターセプターの実装
import axios, { AxiosRequestConfig, AxiosResponse } from 'axios';

// 🔵 オプション：リクエストインターセプター
apiClient.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    // リクエスト送信前の処理
    console.log('リクエスト送信:', config.method?.toUpperCase(), config.url);
    
    // 認証トークンの自動追加
    const token = localStorage.getItem('authToken');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 🔵 オプション：レスポンスインターセプター
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // レスポンス受信後の処理
    console.log('レスポンス受信:', response.status, response.config.url);
    return response;
  },
  (error) => {
    // エラーレスポンスの処理
    console.error('API エラー:', error.response?.status, error.response?.data);
    return Promise.reject(error);
  }
);
```

### 2. リトライ機能

```typescript
// src/services/api.ts - リトライ機能の実装
// 🔵 オプション：失敗時の自動リトライ
const retryRequest = async <T>(
  requestFn: () => Promise<T>, 
  maxRetries: number = 3,
  delay: number = 1000
): Promise<T> => {
  try {
    return await requestFn();
  } catch (error) {
    if (maxRetries > 0) {
      console.log(`${maxRetries}回目のリトライ...`);
      await new Promise(resolve => setTimeout(resolve, delay));
      return retryRequest(requestFn, maxRetries - 1, delay * 2);
    }
    throw error;
  }
};

// リトライ機能付きのAPI関数
export const getDataWithRetry = async (): Promise<any> => {
  return retryRequest(() => getData(), 3, 1000);
};
```

### 3. キャッシュ機能

```typescript
// src/services/api.ts - キャッシュ機能の実装
// 🔵 オプション：シンプルなキャッシュ
const cache = new Map<string, { data: any; timestamp: number }>();
const CACHE_DURATION = 5 * 60 * 1000; // 5分

export const getDataWithCache = async (): Promise<any> => {
  const cacheKey = 'data';
  const cached = cache.get(cacheKey);
  
  // キャッシュが有効な場合
  if (cached && Date.now() - cached.timestamp < CACHE_DURATION) {
    console.log('キャッシュからデータを取得');
    return cached.data;
  }
  
  // キャッシュが無効または存在しない場合
  try {
    const data = await getData();
    
    // キャッシュに保存
    cache.set(cacheKey, {
      data,
      timestamp: Date.now()
    });
    
    return data;
  } catch (error) {
    throw error;
  }
};
```

## 📋 完全な実装例

```typescript
// src/services/api.ts - 完全なAPIクライアント
import axios, { AxiosError, AxiosRequestConfig, AxiosResponse } from 'axios';

// 環境別設定
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

// axiosインスタンスの作成
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// インターセプター
apiClient.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    console.log('リクエスト送信:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => Promise.reject(error)
);

apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    console.log('レスポンス受信:', response.status);
    return response;
  },
  (error) => {
    console.error('API エラー:', error.response?.status);
    return Promise.reject(error);
  }
);

// エラーメッセージ取得
export const getErrorMessage = (error: any): string => {
  if (axios.isAxiosError(error)) {
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    }
    
    switch (error.response?.status) {
      case 400: return 'リクエストが正しくありません';
      case 401: return '認証が必要です';
      case 403: return 'アクセスが拒否されました';
      case 404: return 'リソースが見つかりません';
      case 500: return 'サーバーエラーが発生しました';
      default: return 'ネットワークエラーが発生しました';
    }
  }
  return '予期しないエラーが発生しました';
};

// 基本的なAPI関数
export const getData = async (): Promise<any> => {
  try {
    const response = await apiClient.get('/api/data');
    return response.data;
  } catch (error) {
    const message = getErrorMessage(error);
    throw new Error(message);
  }
};

export const postData = async (data: any): Promise<any> => {
  try {
    const response = await apiClient.post('/api/data', data);
    return response.data;
  } catch (error) {
    const message = getErrorMessage(error);
    throw new Error(message);
  }
};

// リトライ機能
const retryRequest = async <T>(
  requestFn: () => Promise<T>, 
  maxRetries: number = 3
): Promise<T> => {
  try {
    return await requestFn();
  } catch (error) {
    if (maxRetries > 0) {
      await new Promise(resolve => setTimeout(resolve, 1000));
      return retryRequest(requestFn, maxRetries - 1);
    }
    throw error;
  }
};

export const getDataWithRetry = async (): Promise<any> => {
  return retryRequest(() => getData(), 3);
};
```

```typescript
// src/components/ApiExample.tsx - 完全なコンポーネント
import React, { useState, useEffect } from 'react';
import { getData, postData, getDataWithRetry } from '../services/api';

const ApiExample: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [fetchLoading, setFetchLoading] = useState(false);
  const [submitLoading, setSubmitLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      setFetchLoading(true);
      setError(null);
      
      const result = await getData();
      setData(result);
      
    } catch (error) {
      setError(error instanceof Error ? error.message : 'データの取得に失敗しました');
    } finally {
      setFetchLoading(false);
    }
  };

  const handleSubmit = async () => {
    try {
      setSubmitLoading(true);
      setError(null);
      
      const testData = { message: 'テストデータ', timestamp: new Date().toISOString() };
      const result = await postData(testData);
      console.log('送信成功:', result);
      
      // 成功後にデータを再取得
      fetchData();
      
    } catch (error) {
      setError(error instanceof Error ? error.message : 'データの送信に失敗しました');
    } finally {
      setSubmitLoading(false);
    }
  };

  const handleRetry = async () => {
    try {
      setFetchLoading(true);
      setError(null);
      
      const result = await getDataWithRetry();
      setData(result);
      
    } catch (error) {
      setError(error instanceof Error ? error.message : 'リトライ後も失敗しました');
    } finally {
      setFetchLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div style={{ padding: '20px' }}>
      <h2>React API通信の例</h2>
      
      {/* データ表示 */}
      {data && (
        <div style={{ marginBottom: '20px' }}>
          <h3>取得したデータ:</h3>
          <pre style={{ 
            backgroundColor: '#f5f5f5', 
            padding: '10px', 
            borderRadius: '4px' 
          }}>
            {JSON.stringify(data, null, 2)}
          </pre>
        </div>
      )}
      
      {/* 操作ボタン */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
        <button 
          onClick={fetchData} 
          disabled={fetchLoading}
          style={{ padding: '10px 20px' }}
        >
          {fetchLoading ? '取得中...' : 'データを再取得'}
        </button>
        
        <button 
          onClick={handleSubmit} 
          disabled={submitLoading}
          style={{ padding: '10px 20px' }}
        >
          {submitLoading ? '送信中...' : 'テストデータ送信'}
        </button>
        
        <button 
          onClick={handleRetry} 
          disabled={fetchLoading}
          style={{ padding: '10px 20px' }}
        >
          リトライ機能テスト
        </button>
      </div>
      
      {/* エラー表示 */}
      {error && (
        <div style={{ 
          color: 'red', 
          backgroundColor: '#ffe6e6', 
          padding: '10px', 
          borderRadius: '4px',
          border: '1px solid #ff9999'
        }}>
          エラー: {error}
        </div>
      )}
      
      {/* ローディング表示 */}
      {(fetchLoading || submitLoading) && (
        <div style={{ 
          color: 'blue', 
          marginTop: '10px' 
        }}>
          {fetchLoading ? 'データ取得中...' : 'データ送信中...'}
        </div>
      )}
    </div>
  );
};

export default ApiExample;
```

## ⚠️ よくあるエラーと対処法

### エラー1: CORSエラー
```bash
# エラー: Access to XMLHttpRequest has been blocked by CORS policy
# 原因：バックエンドのCORS設定が不適切
# 解決方法：バックエンドでCORS設定を確認・修正
```

### エラー2: ネットワークエラー
```bash
# エラー: Network Error
# 原因：バックエンドサーバーが起動していない、URLが間違っている
# 解決方法：バックエンドサーバーの起動確認、URLの確認
```

### エラー3: タイムアウトエラー
```bash
# エラー: timeout of 10000ms exceeded
# 原因：リクエスト処理に時間がかかりすぎている
# 解決方法：timeout値を増やす、サーバー側の処理を最適化
```

## 🎯 実装の優先度

### 🟢 絶対必須（最初に実装）
1. 基本的なaxios設定
2. シンプルなGET/POSTリクエスト
3. 基本的なエラーハンドリング
4. ローディング状態の表示

### 🟡 推奨（基本動作後に実装）
1. 環境別設定
2. 詳細なエラーハンドリング
3. 型安全性の向上
4. インターセプターの実装

### 🔵 オプション（本格運用時に実装）
1. リトライ機能
2. キャッシュ機能
3. 認証トークンの自動追加
4. リクエスト・レスポンスのログ出力

## 💡 実践のコツ

1. **段階的実装**: 基本的な通信から始めて、徐々に機能を追加
2. **エラー表示**: ユーザーが何をすべきか分かるメッセージを表示
3. **ローディング表示**: 処理中であることを明確に示す
4. **型定義**: TypeScriptを使用してデータの型を明確にする

## 次のステップ

基本的なAPI通信が実装できたら、以下を学習してください：

1. ** 推奨**: [FastAPI基礎実装マニュアル](./FastAPI基礎実装マニュアル.md) - バックエンドAPIの実装
2. ** 推奨**: [API設計・実装ガイドライン](./API設計・実装ガイドライン.md) - より良いAPI設計
3. **🔵 オプション**: [認証・セキュリティ実装マニュアル](./認証・セキュリティ実装マニュアル.md) - セキュリティ強化

## 🔗 参考資料

- [React公式ドキュメント](https://react.dev/) - Reactの基本
- [Axios公式ドキュメント](https://axios-http.com/) - HTTPクライアント
- [TypeScript公式ドキュメント](https://www.typescriptlang.org/) - 型システム

