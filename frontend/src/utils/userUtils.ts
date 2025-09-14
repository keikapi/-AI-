/**
 * ユーザーID生成と管理のユーティリティ関数
 */

/**
 * UUIDを生成する
 * @returns 生成されたUUID文字列
 */
export function generateUserId(): string {
  // 簡易的なUUID生成（本格的な実装ではuuidライブラリを使用）
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

/**
 * ローカルストレージからユーザーIDを取得
 * @returns 保存されているユーザーID、存在しない場合はnull
 */
export function getStoredUserId(): string | null {
  try {
    return localStorage.getItem('chatbot_user_id');
  } catch (error) {
    console.error('ローカルストレージからのユーザーID取得エラー:', error);
    return null;
  }
}

/**
 * ユーザーIDをローカルストレージに保存
 * @param userId 保存するユーザーID
 */
export function storeUserId(userId: string): void {
  try {
    localStorage.setItem('chatbot_user_id', userId);
  } catch (error) {
    console.error('ローカルストレージへのユーザーID保存エラー:', error);
  }
}

/**
 * ローカルストレージからユーザーIDを削除
 */
export function clearStoredUserId(): void {
  try {
    localStorage.removeItem('chatbot_user_id');
  } catch (error) {
    console.error('ローカルストレージからのユーザーID削除エラー:', error);
  }
}
