"use client";
import { useState, useEffect } from "react";
import { Zap, LogOut, BarChart2, Clock, Target, TrendingUp } from "lucide-react";
import { User, SummaryStats, DailyStats, FocusSession, Insight, stats, insights, sessions } from "../lib/api";
import SessionPanel from "./SessionPanel";
import StatsChart from "./StatsChart";
import InsightsPanel from "./InsightsPanel";
import RecentSessions from "./RecentSessions";

interface Props {
  user: User;
  onLogout: () => void;
}

type Tab = "focus" | "stats" | "insights";

export default function Dashboard({ user, onLogout }: Props) {
  const [tab, setTab] = useState<Tab>("focus");
  const [summary, setSummary] = useState<SummaryStats | null>(null);
  const [dailyStats, setDailyStats] = useState<DailyStats[]>([]);
  const [weeklyInsights, setWeeklyInsights] = useState<Insight[]>([]);
  const [recentSessions, setRecentSessions] = useState<FocusSession[]>([]);

  const refresh = async () => {
    try {
      const [sum, daily, ins, sess] = await Promise.all([
        stats.summary(),
        stats.daily(30),
        insights.weekly(),
        sessions.list(10),
      ]);
      setSummary(sum);
      setDailyStats(daily);
      setWeeklyInsights(ins);
      setRecentSessions(sess);
    } catch (err) {
      console.error("Dashboard refresh error:", err);
    }
  };

  useEffect(() => { refresh(); }, []);

  const tabs: { id: Tab; label: string; icon: React.ReactNode }[] = [
    { id: "focus", label: "Focus", icon: <Zap className="w-4 h-4" /> },
    { id: "stats", label: "Stats", icon: <BarChart2 className="w-4 h-4" /> },
    { id: "insights", label: "Insights", icon: <TrendingUp className="w-4 h-4" /> },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-gray-800 px-6 py-4">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2 text-brand-500 font-bold text-xl">
            <Zap className="w-5 h-5" /> FlowState
          </div>

          {/* Summary pills */}
          {summary && (
            <div className="hidden md:flex items-center gap-4 text-sm">
              <div className="flex items-center gap-1.5 text-gray-400">
                <Clock className="w-4 h-4 text-brand-400" />
                <span className="text-gray-200 font-medium">{Math.round(summary.today_minutes)}m</span>
                <span>today</span>
              </div>
              <div className="flex items-center gap-1.5 text-gray-400">
                <Target className="w-4 h-4 text-flow-green" />
                <span className="text-gray-200 font-medium">{summary.today_goal_pct}%</span>
                <span>of goal</span>
              </div>
            </div>
          )}

          <div className="flex items-center gap-3">
            <span className="text-gray-400 text-sm hidden md:block">Hi, {user.username} 👋</span>
            <button onClick={onLogout} className="text-gray-500 hover:text-gray-300 transition-colors">
              <LogOut className="w-5 h-5" />
            </button>
          </div>
        </div>
      </header>

      {/* Tab bar */}
      <div className="border-b border-gray-800 px-6">
        <div className="max-w-5xl mx-auto flex gap-1">
          {tabs.map(t => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                tab === t.id
                  ? "border-brand-500 text-brand-400"
                  : "border-transparent text-gray-500 hover:text-gray-300"
              }`}
            >
              {t.icon} {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Main content */}
      <main className="flex-1 px-6 py-8">
        <div className="max-w-5xl mx-auto">
          {tab === "focus" && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2">
                <SessionPanel user={user} onSessionChange={refresh} />
              </div>
              <div>
                <RecentSessions sessions={recentSessions} />
              </div>
            </div>
          )}

          {tab === "stats" && (
            <StatsChart dailyStats={dailyStats} summary={summary} goalMinutes={user.daily_goal_minutes} />
          )}

          {tab === "insights" && (
            <InsightsPanel insights={weeklyInsights} />
          )}
        </div>
      </main>
    </div>
  );
}
