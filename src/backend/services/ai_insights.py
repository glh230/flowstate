"""
AI Insights Service
Generates intelligent productivity insights from session data using pattern analysis.
In production, this can be enhanced with an LLM (OpenAI, local Ollama, etc.).
"""
import statistics
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models.session import FocusSession
from ..schemas.insights import DailyStats, HourlyPattern, InsightResponse, WeeklyReport


class AIInsightsService:
    """
    Heuristic AI insights engine.
    Analyzes session patterns to generate actionable recommendations.
    """

    # Peak performance time brackets
    TIME_LABELS = {
        (5, 9): "early morning",
        (9, 12): "late morning",
        (12, 14): "midday",
        (14, 17): "afternoon",
        (17, 20): "evening",
        (20, 24): "night",
    }

    @classmethod
    def get_time_label(cls, hour: int) -> str:
        for (start, end), label in cls.TIME_LABELS.items():
            if start <= hour < end:
                return label
        return "late night"

    @classmethod
    def generate_session_insight(cls, session: FocusSession) -> str:
        """Generate a single-session AI insight after completion."""
        insights = []

        if session.actual_duration_minutes and session.planned_duration_minutes:
            pct = (session.actual_duration_minutes / session.planned_duration_minutes) * 100
            if pct >= 95:
                insights.append("🎯 You completed your planned session — great commitment!")
            elif pct >= 70:
                insights.append(f"📊 You completed {pct:.0f}% of your planned time — solid effort.")
            else:
                insights.append(f"⏱️ Session was shorter than planned ({pct:.0f}%) — consider smaller time blocks.")

        if session.interruption_count == 0:
            insights.append("🔇 Zero interruptions — excellent environment control.")
        elif session.interruption_count <= 2:
            insights.append(f"🔔 {session.interruption_count} interruption(s) — manageable. Try 'do not disturb' mode next time.")
        else:
            insights.append(f"⚠️ {session.interruption_count} interruptions detected — high distraction environment.")

        if session.mood_before and session.mood_after:
            delta = session.mood_after - session.mood_before
            if delta > 0:
                insights.append(f"😊 Your mood improved by {delta} point(s) during this session — work as therapy!")
            elif delta < 0:
                insights.append("😔 Your mood dipped slightly — make sure to take a proper break.")
            else:
                insights.append("😐 Stable mood throughout — consistent focus.")

        if session.focus_score:
            if session.focus_score >= 4.0:
                insights.append(f"⚡ Flow state achieved (focus: {session.focus_score:.1f}/5) — ride this wave!")
            elif session.focus_score >= 3.0:
                insights.append(f"✅ Good focus level ({session.focus_score:.1f}/5).")
            else:
                insights.append(f"🧩 Focus was challenging ({session.focus_score:.1f}/5) — try the 2-minute rule to get started next time.")

        return " ".join(insights) if insights else "Session logged. Keep building the habit! 💪"

    @classmethod
    def get_weekly_insights(
        cls,
        db: Session,
        user_id: int,
        daily_goal_minutes: int,
    ) -> List[InsightResponse]:
        """Generate AI insights for weekly report."""
        now = datetime.utcnow()
        week_ago = now - timedelta(days=7)

        sessions: List[FocusSession] = (
            db.query(FocusSession)
            .filter(
                FocusSession.user_id == user_id,
                FocusSession.started_at >= week_ago,
                FocusSession.ended_at.isnot(None),
            )
            .all()
        )

        insights = []

        if not sessions:
            insights.append(InsightResponse(
                insight_type="no_data",
                title="No sessions this week",
                message="Start your first focus session to unlock AI insights! 🚀",
                icon="🌱",
            ))
            return insights

        # Total time insight
        total_minutes = sum(s.actual_duration_minutes or 0 for s in sessions)
        weekly_goal = daily_goal_minutes * 7
        pct = (total_minutes / weekly_goal) * 100 if weekly_goal else 0

        if pct >= 100:
            insights.append(InsightResponse(
                insight_type="goal_achieved",
                title="Weekly Goal Crushed! 🏆",
                message=f"You hit {pct:.0f}% of your weekly focus goal ({total_minutes:.0f}/{weekly_goal} min). Outstanding!",
                icon="🏆",
                data={"total_minutes": total_minutes, "goal_minutes": weekly_goal, "pct": pct},
            ))
        elif pct >= 70:
            insights.append(InsightResponse(
                insight_type="goal_progress",
                title="Strong Week",
                message=f"You reached {pct:.0f}% of your goal. A few more sessions and you'll nail it!",
                icon="📈",
                data={"total_minutes": total_minutes, "goal_minutes": weekly_goal, "pct": pct},
            ))
        else:
            insights.append(InsightResponse(
                insight_type="goal_missed",
                title="Room to Grow",
                message=f"Only {pct:.0f}% of weekly goal completed. Try blocking focus time on your calendar.",
                icon="📅",
                data={"total_minutes": total_minutes, "goal_minutes": weekly_goal, "pct": pct},
            ))

        # Best time of day
        hour_scores: Dict[int, List[float]] = {}
        for s in sessions:
            h = s.started_at.hour
            if s.focus_score:
                hour_scores.setdefault(h, []).append(s.focus_score)

        if hour_scores:
            best_hour = max(hour_scores, key=lambda h: statistics.mean(hour_scores[h]))
            best_label = cls.get_time_label(best_hour)
            insights.append(InsightResponse(
                insight_type="peak_time",
                title=f"Your Peak Hour: {best_hour:02d}:00",
                message=f"You focus best in the {best_label} (avg score: {statistics.mean(hour_scores[best_hour]):.1f}/5). Try scheduling deep work then.",
                icon="⏰",
                data={"best_hour": best_hour, "avg_score": statistics.mean(hour_scores[best_hour])},
            ))

        # Interruption pattern
        avg_interruptions = statistics.mean(s.interruption_count for s in sessions)
        if avg_interruptions > 2:
            insights.append(InsightResponse(
                insight_type="interruptions",
                title="Distraction Alert",
                message=f"Average {avg_interruptions:.1f} interruptions per session. Consider turning on Do Not Disturb or using noise-cancelling headphones.",
                icon="🔔",
                data={"avg_interruptions": avg_interruptions},
            ))
        elif avg_interruptions == 0:
            insights.append(InsightResponse(
                insight_type="no_interruptions",
                title="Distraction-Free Warrior 🛡️",
                message="Zero average interruptions this week. Your environment setup is elite.",
                icon="🛡️",
            ))

        # Streak check
        dates = sorted(set(s.started_at.date() for s in sessions))
        streak = cls._calculate_streak(dates)
        if streak >= 3:
            insights.append(InsightResponse(
                insight_type="streak",
                title=f"{streak}-Day Streak! 🔥",
                message=f"You've focused for {streak} days in a row. Consistency is the secret weapon of top performers.",
                icon="🔥",
                data={"streak": streak},
            ))

        # Session type variety
        type_counts: Dict[str, int] = {}
        for s in sessions:
            type_counts[s.session_type] = type_counts.get(s.session_type, 0) + 1
        top_type = max(type_counts, key=lambda t: type_counts[t])
        insights.append(InsightResponse(
            insight_type="session_type",
            title=f"Favorite Mode: {top_type.replace('_', ' ').title()}",
            message=f"You used '{top_type.replace('_', ' ')}' sessions most often ({type_counts[top_type]}x). Mix in other modes to avoid monotony.",
            icon="🎯",
            data={"type_counts": type_counts},
        ))

        return insights

    @staticmethod
    def _calculate_streak(dates) -> int:
        """Calculate current consecutive day streak."""
        if not dates:
            return 0
        streak = 1
        today = datetime.utcnow().date()
        dates_sorted = sorted(dates, reverse=True)
        if dates_sorted[0] < today - timedelta(days=1):
            return 0  # Streak broken
        for i in range(len(dates_sorted) - 1):
            if (dates_sorted[i] - dates_sorted[i + 1]).days == 1:
                streak += 1
            else:
                break
        return streak

    @classmethod
    def get_hourly_patterns(cls, db: Session, user_id: int) -> List[HourlyPattern]:
        """Get focus performance patterns by hour of day."""
        sessions = (
            db.query(FocusSession)
            .filter(
                FocusSession.user_id == user_id,
                FocusSession.ended_at.isnot(None),
                FocusSession.focus_score.isnot(None),
            )
            .all()
        )

        patterns: Dict[int, Dict] = {}
        for s in sessions:
            h = s.started_at.hour
            if h not in patterns:
                patterns[h] = {"scores": [], "durations": []}
            patterns[h]["scores"].append(s.focus_score)
            if s.actual_duration_minutes:
                patterns[h]["durations"].append(s.actual_duration_minutes)

        result = []
        for hour, data in sorted(patterns.items()):
            result.append(HourlyPattern(
                hour=hour,
                avg_focus_score=statistics.mean(data["scores"]),
                session_count=len(data["scores"]),
                avg_duration=statistics.mean(data["durations"]) if data["durations"] else 0,
            ))
        return result
