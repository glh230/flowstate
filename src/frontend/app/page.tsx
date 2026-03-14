"use client";
import { useState, useEffect } from "react";
import { useAuth } from "../hooks/useAuth";
import LoginForm from "../components/LoginForm";
import Dashboard from "../components/Dashboard";

export default function Home() {
  const { user, loading, login, register, logout } = useAuth();
  const [authMode, setAuthMode] = useState<"login" | "register">("login");

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse text-brand-500 text-2xl font-bold">FlowState ⚡</div>
      </div>
    );
  }

  if (!user) {
    return (
      <LoginForm
        mode={authMode}
        onLogin={login}
        onRegister={register}
        onToggleMode={() => setAuthMode(m => m === "login" ? "register" : "login")}
      />
    );
  }

  return <Dashboard user={user} onLogout={logout} />;
}
