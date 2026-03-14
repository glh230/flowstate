"use client";
import { Insight } from "../lib/api";

interface Props {
  insights: Insight[];
}

export default function InsightsPanel({ insights }: Props) {
  if (insights.length === 0) {
    return (
      <div className="card text-center py-12">
        <div className="text-4xl mb-3">🌱</div>
        <p className="text-gray-400">Complete some sessions to unlock AI insights!</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h2 className="text-lg font-bold">Weekly AI Insights</h2>
      <div className="grid gap-4 md:grid-cols-2">
        {insights.map((insight, i) => (
          <div
            key={i}
            className="card border-l-4 border-brand-600 hover:border-brand-400 transition-colors"
          >
            <div className="flex items-start gap-3">
              <span className="text-2xl">{insight.icon}</span>
              <div>
                <h3 className="font-semibold text-gray-100">{insight.title}</h3>
                <p className="text-sm text-gray-400 mt-1 leading-relaxed">{insight.message}</p>
              </div>
            </div>

            {/* Optional data visualization */}
            {insight.data && insight.insight_type === "goal_progress" && (
              <div className="mt-3">
                <div className="w-full bg-gray-800 rounded-full h-1.5">
                  <div
                    className="bg-brand-500 h-1.5 rounded-full"
                    style={{ width: `${Math.min((insight.data.pct as number), 100)}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
