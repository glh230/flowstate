"use client";
import { useState, useEffect } from "react";
import { Play, Square, AlertCircle } from "lucide-react";
import { User, FocusSession, sessions, APIError } from "../lib/api";
import { useTimer } from "../hooks/useTimer";
import RatingInput from "./RatingInput";

interface Props {
  user: User;
  onSessionChange: () => void;
}

type Phase = "idle" | "starting" | "active" | "ending" | "done";

export default function SessionPanel({ user, onSessionChange }: Props) {
  const [phase, setPhase] = useState<Phase>("idle");
  const [activeSession, setActiveSession] = useState<FocusSession | null>(null);
  const [form, setForm] = useState({
    title: "",
    session_type: "deep_work",
    planned_duration_minutes: 25,
    energy_level: 3,
    mood_before: 3,
    tags: "",
  });
  const [endForm, setEndForm] = useState({
    mood_after: 3,
    productivity_rating: 4,
    focus_score: 3.5,
    interruption_count: 0,
    notes: "",
  });
  const [completedSession, setCompletedSession] = useState<FocusSession | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const timer = useTimer(form.planned_duration_minutes);

  // Check for existing active session on mount
  useEffect(() => {
    sessions.getActive().then(active => {
      if (active) {
        setActiveSession(active);
        setPhase("active");
        timer.start();
      }
    });
  }, []);

  const startSession = async () => {
    if (!form.title.trim()) { setError("Please enter a session title"); return; }
    setError("");
    setLoading(true);
    try {
      const session = await sessions.start(form);
      setActiveSession(session);
      setPhase("active");
      timer.start();
      onSessionChange();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start session");
    } finally {
      setLoading(false);
    }
  };

  const endSession = async () => {
    if (!activeSession) return;
    setLoading(true);
    setError("");
    try {
      const ended = await sessions.end(activeSession.id, endForm);
      setCompletedSession(ended);
      setActiveSession(null);
      setPhase("done");
      timer.reset();
      onSessionChange();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to end session");
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setPhase("idle");
    setCompletedSession(null);
    setForm(f => ({ ...f, title: "" }));
  };

  const SESSION_TYPES = [
    { value: "deep_work", label: "Deep Work 🧠" },
    { value: "pomodoro", label: "Pomodoro 🍅" },
    { value: "flow", label: "Flow State ⚡" },
    { value: "creative", label: "Creative 🎨" },
    { value: "review", label: "Review 📋" },
  ];

  return (
    <div className="card space-y-6">
      {/* Idle: Start form */}
      {phase === "idle" && (
        <>
          <h2 className="text-lg font-bold">Start a Focus Session</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">What are you working on?</label>
              <input
                className="input text-lg"
                value={form.title}
                onChange={e => setForm(f => ({ ...f, title: e.target.value }))}
                placeholder="e.g. Write API docs, Fix bug #42..."
                onKeyDown={e => e.key === "Enter" && startSession()}
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Session type</label>
                <select
                  className="input"
                  value={form.session_type}
                  onChange={e => setForm(f => ({ ...f, session_type: e.target.value }))}
                >
                  {SESSION_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1">Duration (min)</label>
                <input
                  className="input"
                  type="number"
                  min={1}
                  max={480}
                  value={form.planned_duration_minutes}
                  onChange={e => setForm(f => ({ ...f, planned_duration_minutes: parseInt(e.target.value) || 25 }))}
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <RatingInput
                label="Energy level"
                value={form.energy_level}
                onChange={v => setForm(f => ({ ...f, energy_level: v }))}
                emojis={["😴", "😑", "😊", "⚡", "🚀"]}
              />
              <RatingInput
                label="Mood going in"
                value={form.mood_before}
                onChange={v => setForm(f => ({ ...f, mood_before: v }))}
                emojis={["😔", "😐", "🙂", "😊", "🤩"]}
              />
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1">Tags (optional)</label>
              <input
                className="input"
                value={form.tags}
                onChange={e => setForm(f => ({ ...f, tags: e.target.value }))}
                placeholder="coding, writing, design..."
              />
            </div>

            {error && <p className="text-red-400 text-sm">{error}</p>}

            <button onClick={startSession} disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2 py-3">
              <Play className="w-5 h-5" />
              {loading ? "Starting..." : "Start Session"}
            </button>
          </div>
        </>
      )}

      {/* Active session */}
      {phase === "active" && activeSession && (
        <>
          <div className="text-center space-y-2">
            <div className="text-xs text-gray-500 uppercase tracking-wider">In progress</div>
            <h2 className="text-xl font-bold">{activeSession.title}</h2>
            <div className="text-6xl font-mono font-bold text-brand-400 py-4">{timer.formatted}</div>

            {/* Progress ring-style bar */}
            <div className="w-full bg-gray-800 rounded-full h-2">
              <div
                className="bg-brand-500 h-2 rounded-full transition-all duration-1000"
                style={{ width: `${timer.progress}%` }}
              />
            </div>
            <p className="text-sm text-gray-500">
              {activeSession.planned_duration_minutes} min planned · {activeSession.session_type.replace("_", " ")}
            </p>
          </div>

          <div className="space-y-3">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Interruption count</label>
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setEndForm(f => ({ ...f, interruption_count: Math.max(0, f.interruption_count - 1) }))}
                  className="btn-secondary px-3 py-1"
                >−</button>
                <span className="text-2xl font-bold text-center w-12">{endForm.interruption_count}</span>
                <button
                  onClick={() => setEndForm(f => ({ ...f, interruption_count: f.interruption_count + 1 }))}
                  className="btn-secondary px-3 py-1"
                >+</button>
              </div>
            </div>
          </div>

          {error && <p className="text-red-400 text-sm">{error}</p>}

          <button
            onClick={() => setPhase("ending")}
            className="w-full py-3 bg-red-900/40 hover:bg-red-900/60 border border-red-800 text-red-300 rounded-xl font-semibold flex items-center justify-center gap-2 transition-colors"
          >
            <Square className="w-5 h-5" /> End Session
          </button>
        </>
      )}

      {/* End session: ratings */}
      {phase === "ending" && (
        <>
          <h2 className="text-lg font-bold">How'd it go? 🎯</h2>
          <div className="space-y-4">
            <RatingInput
              label="Mood after"
              value={endForm.mood_after}
              onChange={v => setEndForm(f => ({ ...f, mood_after: v }))}
              emojis={["😔", "😐", "🙂", "😊", "🤩"]}
            />
            <RatingInput
              label="Productivity"
              value={endForm.productivity_rating}
              onChange={v => setEndForm(f => ({ ...f, productivity_rating: v }))}
              emojis={["💤", "🐌", "🚶", "🏃", "🚀"]}
            />
            <div>
              <label className="block text-sm text-gray-400 mb-1">Focus score (0-5)</label>
              <input
                className="input"
                type="range"
                min={0}
                max={5}
                step={0.5}
                value={endForm.focus_score}
                onChange={e => setEndForm(f => ({ ...f, focus_score: parseFloat(e.target.value) }))}
              />
              <div className="text-center text-brand-400 font-bold">{endForm.focus_score} / 5</div>
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Notes (optional)</label>
              <textarea
                className="input h-20 resize-none"
                value={endForm.notes}
                onChange={e => setEndForm(f => ({ ...f, notes: e.target.value }))}
                placeholder="What went well? What would you change?"
              />
            </div>
            {error && <p className="text-red-400 text-sm">{error}</p>}
            <div className="flex gap-3">
              <button onClick={() => setPhase("active")} className="btn-secondary flex-1">← Back</button>
              <button onClick={endSession} disabled={loading} className="btn-primary flex-1">
                {loading ? "Saving..." : "Complete Session ✓"}
              </button>
            </div>
          </div>
        </>
      )}

      {/* Done: AI insight */}
      {phase === "done" && completedSession && (
        <>
          <div className="text-center">
            <div className="text-4xl mb-2">🎉</div>
            <h2 className="text-xl font-bold">Session Complete!</h2>
            <p className="text-gray-400 text-sm mt-1">
              {Math.round(completedSession.actual_duration_minutes || 0)} min · {completedSession.session_type.replace("_", " ")}
            </p>
          </div>

          {completedSession.ai_insight && (
            <div className="bg-brand-900/30 border border-brand-800/50 rounded-xl p-4">
              <div className="text-xs text-brand-400 font-semibold mb-2 uppercase tracking-wider">✨ AI Insight</div>
              <p className="text-gray-200 text-sm leading-relaxed">{completedSession.ai_insight}</p>
            </div>
          )}

          <button onClick={reset} className="btn-primary w-full">Start Another Session</button>
        </>
      )}
    </div>
  );
}
