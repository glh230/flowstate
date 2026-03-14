/**
 * FlowState API client
 * Handles auth tokens and typed requests to the FastAPI backend.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class APIError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "APIError";
  }
}

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("flowstate_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {}
    throw new APIError(res.status, detail);
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

// ─── Auth ────────────────────────────────────────────────────────────────────
export interface User {
  id: number;
  username: string;
  email: string;
  timezone: string;
  daily_goal_minutes: number;
  is_active: boolean;
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export const auth = {
  register: (data: { username: string; email: string; password: string; daily_goal_minutes?: number }) =>
    request<User>("/api/users/register", { method: "POST", body: JSON.stringify(data) }),

  login: (username: string, password: string): Promise<LoginResponse> =>
    request<LoginResponse>("/api/users/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),

  me: () => request<User>("/api/users/me"),

  updateMe: (data: { timezone?: string; daily_goal_minutes?: number }) =>
    request<User>("/api/users/me", { method: "PATCH", body: JSON.stringify(data) }),
};

// ─── Sessions ────────────────────────────────────────────────────────────────
export interface FocusSession {
  id: number;
  user_id: number;
  title: string;
  description: string | null;
  session_type: string;
  tags: string;
  started_at: string;
  ended_at: string | null;
  planned_duration_minutes: number;
  actual_duration_minutes: number | null;
  focus_score: number | null;
  energy_level: number | null;
  mood_before: number | null;
  mood_after: number | null;
  productivity_rating: number | null;
  interruption_count: number;
  notes: string | null;
  ai_insight: string | null;
  created_at: string;
}

export const sessions = {
  start: (data: {
    title: string;
    session_type?: string;
    planned_duration_minutes?: number;
    energy_level?: number;
    mood_before?: number;
    tags?: string;
    description?: string;
  }) => request<FocusSession>("/api/sessions/start", { method: "POST", body: JSON.stringify(data) }),

  end: (id: number, data: {
    mood_after?: number;
    productivity_rating?: number;
    focus_score?: number;
    interruption_count?: number;
    notes?: string;
  }) => request<FocusSession>(`/api/sessions/${id}/end`, { method: "POST", body: JSON.stringify(data) }),

  getActive: () => request<FocusSession | null>("/api/sessions/active"),

  list: (limit = 20, offset = 0) =>
    request<FocusSession[]>(`/api/sessions/?limit=${limit}&offset=${offset}`),

  get: (id: number) => request<FocusSession>(`/api/sessions/${id}`),

  update: (id: number, data: Partial<FocusSession>) =>
    request<FocusSession>(`/api/sessions/${id}`, { method: "PATCH", body: JSON.stringify(data) }),

  delete: (id: number) =>
    request<void>(`/api/sessions/${id}`, { method: "DELETE" }),
};

// ─── Stats ───────────────────────────────────────────────────────────────────
export interface DailyStats {
  date: string;
  total_minutes: number;
  session_count: number;
  avg_focus_score: number | null;
  avg_productivity: number | null;
}

export interface SummaryStats {
  today_minutes: number;
  today_sessions: number;
  today_goal_minutes: number;
  today_goal_pct: number;
  total_sessions_all_time: number;
}

export const stats = {
  summary: () => request<SummaryStats>("/api/stats/summary"),
  daily: (days = 30) => request<DailyStats[]>(`/api/stats/daily?days=${days}`),
};

// ─── Insights ────────────────────────────────────────────────────────────────
export interface Insight {
  insight_type: string;
  title: string;
  message: string;
  data: Record<string, unknown> | null;
  icon: string;
}

export interface HourlyPattern {
  hour: number;
  avg_focus_score: number;
  session_count: number;
  avg_duration: number;
}

export const insights = {
  weekly: () => request<Insight[]>("/api/insights/weekly"),
  hourlyPatterns: () => request<HourlyPattern[]>("/api/insights/hourly-patterns"),
};
