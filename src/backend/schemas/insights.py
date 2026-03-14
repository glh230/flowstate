"""Insights and analytics Pydantic schemas."""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class InsightResponse(BaseModel):
    insight_type: str
    title: str
    message: str
    data: Optional[Dict[str, Any]] = None
    icon: str = "💡"


class DailyStats(BaseModel):
    date: str
    total_minutes: float
    session_count: int
    avg_focus_score: Optional[float]
    avg_productivity: Optional[float]


class WeeklyReport(BaseModel):
    week_start: str
    week_end: str
    total_sessions: int
    total_minutes: float
    avg_daily_minutes: float
    best_day: Optional[str]
    best_session_type: Optional[str]
    avg_focus_score: Optional[float]
    goal_achievement_pct: float
    daily_breakdown: List[DailyStats]
    insights: List[InsightResponse]
    streak_days: int


class HourlyPattern(BaseModel):
    hour: int
    avg_focus_score: float
    session_count: int
    avg_duration: float
