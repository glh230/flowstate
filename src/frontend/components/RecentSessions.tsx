"use client";
import { FocusSession } from "../lib/api";
import { formatDistanceToNow, parseISO } from "date-fns";
import { Clock, Zap } from "lucide-react";

interface Props {
  sessions: FocusSession[];
}

const TYPE_ICONS: Record<string, string> = {
  deep_work: "🧠",
  pomodoro: "🍅",
  flow: "⚡",
  creative: "🎨",
  review: "📋",
};

export default function RecentSessions({ sessions }: Props) {
  return (
    <div className="card">
      <h3 className="font-semibold mb-4 flex items-center gap-2">
        <Clock className="w-4 h-4 text-gray-500" /> Recent Sessions
      </h3>
      {sessions.length === 0 ? (
        <p className="text-gray-500 text-sm">No sessions yet.</p>
      ) : (
        <div className="space-y-3">
          {sessions.map(s => (
            <div key={s.id} className="border-b border-gray-800 pb-3 last:border-0 last:pb-0">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-200 truncate flex-1 mr-2">
                  {TYPE_ICONS[s.session_type] || "🎯"} {s.title}
                </span>
                {s.ended_at ? (
                  <span className="text-xs text-brand-400 whitespace-nowrap font-medium">
                    {Math.round(s.actual_duration_minutes || 0)}m
                  </span>
                ) : (
                  <span className="text-xs text-flow-green font-medium animate-pulse">LIVE</span>
                )}
              </div>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-xs text-gray-600">
                  {formatDistanceToNow(parseISO(s.started_at), { addSuffix: true })}
                </span>
                {s.focus_score && (
                  <span className="text-xs text-gray-500 flex items-center gap-0.5">
                    <Zap className="w-3 h-3 text-brand-400" /> {s.focus_score.toFixed(1)}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
