"""Stats router: aggregated productivity statistics."""
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.session import FocusSession
from ..models.user import User
from ..schemas.insights import DailyStats, WeeklyReport
from ..services.ai_insights import AIInsightsService
from .users import get_current_user

router = APIRouter()


@router.get("/daily", response_model=List[DailyStats])
def get_daily_stats(
    days: int = Query(30, ge=7, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get daily aggregated stats for the past N days."""
    since = datetime.utcnow() - timedelta(days=days)
    sessions = (
        db.query(FocusSession)
        .filter(
            FocusSession.user_id == current_user.id,
            FocusSession.started_at >= since,
            FocusSession.ended_at.isnot(None),
        )
        .all()
    )

    # Group by date
    by_date: dict = {}
    for s in sessions:
        date_str = s.started_at.date().isoformat()
        if date_str not in by_date:
            by_date[date_str] = {"sessions": [], "minutes": 0}
        by_date[date_str]["sessions"].append(s)
        by_date[date_str]["minutes"] += s.actual_duration_minutes or 0

    result = []
    for date_str, data in sorted(by_date.items()):
        slist = data["sessions"]
        scores = [s.focus_score for s in slist if s.focus_score]
        prods = [s.productivity_rating for s in slist if s.productivity_rating]
        result.append(DailyStats(
            date=date_str,
            total_minutes=round(data["minutes"], 1),
            session_count=len(slist),
            avg_focus_score=round(sum(scores) / len(scores), 2) if scores else None,
            avg_productivity=round(sum(prods) / len(prods), 2) if prods else None,
        ))
    return result


@router.get("/weekly-report", response_model=WeeklyReport)
def get_weekly_report(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get full weekly report with AI insights."""
    now = datetime.utcnow()
    week_start = now - timedelta(days=7)

    sessions = (
        db.query(FocusSession)
        .filter(
            FocusSession.user_id == current_user.id,
            FocusSession.started_at >= week_start,
            FocusSession.ended_at.isnot(None),
        )
        .all()
    )

    # Daily breakdown
    by_date: dict = {}
    for s in sessions:
        date_str = s.started_at.date().isoformat()
        by_date.setdefault(date_str, []).append(s)

    daily_stats = []
    for date_str, slist in sorted(by_date.items()):
        minutes = sum(s.actual_duration_minutes or 0 for s in slist)
        scores = [s.focus_score for s in slist if s.focus_score]
        prods = [s.productivity_rating for s in slist if s.productivity_rating]
        daily_stats.append(DailyStats(
            date=date_str,
            total_minutes=round(minutes, 1),
            session_count=len(slist),
            avg_focus_score=round(sum(scores) / len(scores), 2) if scores else None,
            avg_productivity=round(sum(prods) / len(prods), 2) if prods else None,
        ))

    total_minutes = sum(d.total_minutes for d in daily_stats)
    weekly_goal = current_user.daily_goal_minutes * 7
    goal_pct = (total_minutes / weekly_goal * 100) if weekly_goal else 0

    best_day = max(daily_stats, key=lambda d: d.total_minutes).date if daily_stats else None

    # Best session type
    type_counts: dict = {}
    for s in sessions:
        type_counts[s.session_type] = type_counts.get(s.session_type, 0) + 1
    best_type = max(type_counts, key=lambda t: type_counts[t]) if type_counts else None

    # Focus score average
    all_scores = [s.focus_score for s in sessions if s.focus_score]
    avg_focus = round(sum(all_scores) / len(all_scores), 2) if all_scores else None

    # Streak
    dates = sorted(set(s.started_at.date() for s in sessions))
    streak = AIInsightsService._calculate_streak(dates)

    insights = AIInsightsService.get_weekly_insights(db, current_user.id, current_user.daily_goal_minutes)

    return WeeklyReport(
        week_start=week_start.date().isoformat(),
        week_end=now.date().isoformat(),
        total_sessions=len(sessions),
        total_minutes=round(total_minutes, 1),
        avg_daily_minutes=round(total_minutes / 7, 1),
        best_day=best_day,
        best_session_type=best_type,
        avg_focus_score=avg_focus,
        goal_achievement_pct=round(goal_pct, 1),
        daily_breakdown=daily_stats,
        insights=insights,
        streak_days=streak,
    )


@router.get("/summary")
def get_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Quick summary stats for dashboard header."""
    today = datetime.utcnow().date()
    today_sessions = (
        db.query(FocusSession)
        .filter(
            FocusSession.user_id == current_user.id,
            FocusSession.started_at >= datetime.combine(today, datetime.min.time()),
            FocusSession.ended_at.isnot(None),
        )
        .all()
    )
    today_minutes = sum(s.actual_duration_minutes or 0 for s in today_sessions)

    total_sessions = db.query(FocusSession).filter(FocusSession.user_id == current_user.id).count()

    return {
        "today_minutes": round(today_minutes, 1),
        "today_sessions": len(today_sessions),
        "today_goal_minutes": current_user.daily_goal_minutes,
        "today_goal_pct": round((today_minutes / current_user.daily_goal_minutes * 100), 1) if current_user.daily_goal_minutes else 0,
        "total_sessions_all_time": total_sessions,
    }
