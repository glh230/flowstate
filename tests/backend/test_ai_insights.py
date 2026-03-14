"""Tests for AI insights service."""
import pytest
from unittest.mock import MagicMock
from datetime import datetime, timedelta

from src.backend.services.ai_insights import AIInsightsService
from src.backend.models.session import FocusSession


def make_session(**kwargs) -> FocusSession:
    defaults = {
        "id": 1,
        "user_id": 1,
        "title": "Test",
        "session_type": "deep_work",
        "planned_duration_minutes": 25,
        "actual_duration_minutes": 25,
        "focus_score": 4.0,
        "energy_level": 4,
        "mood_before": 3,
        "mood_after": 4,
        "productivity_rating": 4,
        "interruption_count": 0,
        "started_at": datetime.utcnow(),
        "ended_at": datetime.utcnow(),
        "notes": None,
        "ai_insight": None,
    }
    defaults.update(kwargs)
    s = FocusSession()
    for k, v in defaults.items():
        setattr(s, k, v)
    return s


def test_generate_session_insight_no_interruptions():
    s = make_session(interruption_count=0, focus_score=4.5)
    insight = AIInsightsService.generate_session_insight(s)
    assert "Zero interruptions" in insight or "Flow state" in insight


def test_generate_session_insight_mood_improvement():
    s = make_session(mood_before=2, mood_after=5)
    insight = AIInsightsService.generate_session_insight(s)
    assert "mood improved" in insight.lower()


def test_generate_session_insight_many_interruptions():
    s = make_session(interruption_count=5)
    insight = AIInsightsService.generate_session_insight(s)
    assert "interruption" in insight.lower()


def test_calculate_streak_consecutive():
    from datetime import date
    today = date.today()
    dates = [today - timedelta(days=i) for i in range(5)]
    assert AIInsightsService._calculate_streak(dates) == 5


def test_calculate_streak_broken():
    from datetime import date
    today = date.today()
    dates = [today, today - timedelta(days=3)]
    # Streak broken, only today counts
    streak = AIInsightsService._calculate_streak(dates)
    assert streak <= 1


def test_get_time_label():
    assert AIInsightsService.get_time_label(10) == "late morning"
    assert AIInsightsService.get_time_label(14) == "afternoon"
    assert AIInsightsService.get_time_label(20) == "night"
