"use client";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from "recharts";
import { DailyStats, SummaryStats } from "../lib/api";
import { format, parseISO } from "date-fns";

interface Props {
  dailyStats: DailyStats[];
  summary: SummaryStats | null;
  goalMinutes: number;
}

export default function StatsChart({ dailyStats, summary, goalMinutes }: Props) {
  const chartData = dailyStats.map(d => ({
    date: format(parseISO(d.date), "MMM d"),
    minutes: d.total_minutes,
    sessions: d.session_count,
    focus: d.avg_focus_score ? Math.round(d.avg_focus_score * 20) : 0, // scale to 0-100
  }));

  const totalMinutes = dailyStats.reduce((s, d) => s + d.total_minutes, 0);
  const totalSessions = dailyStats.reduce((s, d) => s + d.session_count, 0);
  const avgMinutes = dailyStats.length > 0 ? totalMinutes / dailyStats.length : 0;

  return (
    <div className="space-y-6">
      {/* Summary cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: "Total Minutes (30d)", value: Math.round(totalMinutes), suffix: "m", color: "text-brand-400" },
          { label: "Total Sessions (30d)", value: totalSessions, suffix: "", color: "text-flow-green" },
          { label: "Avg Daily Minutes", value: Math.round(avgMinutes), suffix: "m", color: "text-flow-amber" },
          { label: "Today vs Goal", value: summary?.today_goal_pct ?? 0, suffix: "%", color: "text-blue-400" },
        ].map(stat => (
          <div key={stat.label} className="card text-center">
            <div className={`text-3xl font-bold ${stat.color}`}>{stat.value}{stat.suffix}</div>
            <div className="text-xs text-gray-500 mt-1">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Chart */}
      <div className="card">
        <h3 className="text-base font-semibold mb-4">Daily Focus Minutes (Last 30 Days)</h3>
        {chartData.length === 0 ? (
          <div className="text-center text-gray-500 py-12">No data yet. Start a session! 🚀</div>
        ) : (
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={chartData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="date" tick={{ fill: "#6b7280", fontSize: 11 }} />
              <YAxis tick={{ fill: "#6b7280", fontSize: 11 }} />
              <Tooltip
                contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: 8 }}
                labelStyle={{ color: "#e5e7eb" }}
                itemStyle={{ color: "#a78bfa" }}
              />
              <ReferenceLine y={goalMinutes} stroke="#10b981" strokeDasharray="4 4" label={{ value: "Goal", fill: "#10b981", fontSize: 11 }} />
              <Bar dataKey="minutes" fill="#7c3aed" radius={[4, 4, 0, 0]} name="Minutes" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      {/* Sessions per day table */}
      {dailyStats.length > 0 && (
        <div className="card">
          <h3 className="text-base font-semibold mb-4">Session Log</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-500 border-b border-gray-800">
                  <th className="text-left py-2 pr-4">Date</th>
                  <th className="text-right py-2 pr-4">Sessions</th>
                  <th className="text-right py-2 pr-4">Minutes</th>
                  <th className="text-right py-2">Avg Focus</th>
                </tr>
              </thead>
              <tbody>
                {[...dailyStats].reverse().map(d => (
                  <tr key={d.date} className="border-b border-gray-800/50 hover:bg-gray-800/30">
                    <td className="py-2 pr-4 text-gray-300">{format(parseISO(d.date), "EEE, MMM d")}</td>
                    <td className="py-2 pr-4 text-right text-gray-400">{d.session_count}</td>
                    <td className="py-2 pr-4 text-right text-brand-400 font-medium">{Math.round(d.total_minutes)}m</td>
                    <td className="py-2 text-right">
                      {d.avg_focus_score ? (
                        <span className={d.avg_focus_score >= 4 ? "text-flow-green" : d.avg_focus_score >= 3 ? "text-flow-amber" : "text-gray-400"}>
                          {d.avg_focus_score.toFixed(1)}/5
                        </span>
                      ) : <span className="text-gray-600">—</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
