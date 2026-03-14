"use client";
import { useState } from "react";
import { Zap } from "lucide-react";
import { User } from "../lib/api";

interface Props {
  mode: "login" | "register";
  onLogin: (username: string, password: string) => Promise<User>;
  onRegister: (data: { username: string; email: string; password: string; daily_goal_minutes?: number }) => Promise<User>;
  onToggleMode: () => void;
}

export default function LoginForm({ mode, onLogin, onRegister, onToggleMode }: Props) {
  const [form, setForm] = useState({ username: "", email: "", password: "", daily_goal_minutes: 240 });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handle = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "login") {
        await onLogin(form.username, form.password);
      } else {
        await onRegister({ username: form.username, email: form.email, password: form.password, daily_goal_minutes: form.daily_goal_minutes });
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 text-brand-500 text-3xl font-bold">
            <Zap className="w-8 h-8" /> FlowState
          </div>
          <p className="text-gray-400 mt-2 text-sm">AI-powered deep work tracker</p>
        </div>

        <div className="card">
          <h2 className="text-xl font-bold mb-6">
            {mode === "login" ? "Welcome back" : "Create account"}
          </h2>

          <form onSubmit={handle} className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Username</label>
              <input
                className="input"
                value={form.username}
                onChange={e => setForm(f => ({ ...f, username: e.target.value }))}
                placeholder="yourname"
                required
                autoComplete="username"
              />
            </div>

            {mode === "register" && (
              <div>
                <label className="block text-sm text-gray-400 mb-1">Email</label>
                <input
                  className="input"
                  type="email"
                  value={form.email}
                  onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
                  placeholder="you@example.com"
                  required
                />
              </div>
            )}

            <div>
              <label className="block text-sm text-gray-400 mb-1">Password</label>
              <input
                className="input"
                type="password"
                value={form.password}
                onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                placeholder="••••••••"
                required
                autoComplete={mode === "login" ? "current-password" : "new-password"}
              />
            </div>

            {mode === "register" && (
              <div>
                <label className="block text-sm text-gray-400 mb-1">Daily focus goal (minutes)</label>
                <input
                  className="input"
                  type="number"
                  min={30}
                  max={720}
                  value={form.daily_goal_minutes}
                  onChange={e => setForm(f => ({ ...f, daily_goal_minutes: parseInt(e.target.value) }))}
                />
              </div>
            )}

            {error && (
              <div className="bg-red-900/30 border border-red-800 text-red-300 rounded-xl px-4 py-2 text-sm">
                {error}
              </div>
            )}

            <button type="submit" className="btn-primary w-full" disabled={loading}>
              {loading ? "Loading..." : mode === "login" ? "Sign in" : "Create account"}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-4">
            {mode === "login" ? "No account?" : "Already have one?"}{" "}
            <button onClick={onToggleMode} className="text-brand-400 hover:text-brand-300 transition-colors">
              {mode === "login" ? "Register" : "Sign in"}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}
