/**
 * Local storage helpers for auth token and user data.
 */

const TOKEN_KEY = "flowstate_token";
const USER_KEY = "flowstate_user";

export const storage = {
  setToken: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  getToken: () => localStorage.getItem(TOKEN_KEY),
  clearToken: () => localStorage.removeItem(TOKEN_KEY),

  setUser: (user: object) => localStorage.setItem(USER_KEY, JSON.stringify(user)),
  getUser: <T>(): T | null => {
    const v = localStorage.getItem(USER_KEY);
    if (!v) return null;
    try { return JSON.parse(v); } catch { return null; }
  },
  clearUser: () => localStorage.removeItem(USER_KEY),

  clear: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },
};
