"use client";
import { useState, useEffect, useCallback } from "react";
import { auth, User } from "../lib/api";
import { storage } from "../lib/storage";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const stored = storage.getUser<User>();
    const token = storage.getToken();
    if (stored && token) {
      setUser(stored);
      // Validate token in background
      auth.me().then(setUser).catch(() => {
        storage.clear();
        setUser(null);
      }).finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = useCallback(async (username: string, password: string) => {
    const res = await auth.login(username, password);
    storage.setToken(res.access_token);
    storage.setUser(res.user);
    setUser(res.user);
    return res.user;
  }, []);

  const register = useCallback(async (data: { username: string; email: string; password: string; daily_goal_minutes?: number }) => {
    await auth.register(data);
    return login(data.username, data.password);
  }, [login]);

  const logout = useCallback(() => {
    storage.clear();
    setUser(null);
  }, []);

  return { user, loading, login, register, logout };
}
