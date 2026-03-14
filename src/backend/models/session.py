"""Focus session model."""
import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from ..database import Base


class SessionType(str, enum.Enum):
    DEEP_WORK = "deep_work"
    POMODORO = "pomodoro"
    FLOW = "flow"
    CREATIVE = "creative"
    REVIEW = "review"


class MoodRating(int, enum.Enum):
    POOR = 1
    FAIR = 2
    GOOD = 3
    GREAT = 4
    EXCELLENT = 5


class FocusSession(Base):
    __tablename__ = "focus_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Session metadata
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    session_type = Column(String(20), default=SessionType.DEEP_WORK)
    tags = Column(String(500), default="")  # comma-separated tags

    # Timing
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    planned_duration_minutes = Column(Integer, default=25)
    actual_duration_minutes = Column(Float, nullable=True)

    # Quality metrics (1-5 scale)
    focus_score = Column(Float, nullable=True)       # How focused were you?
    energy_level = Column(Integer, nullable=True)    # Energy going in (1-5)
    mood_before = Column(Integer, nullable=True)     # Mood before session (1-5)
    mood_after = Column(Integer, nullable=True)      # Mood after session (1-5)
    productivity_rating = Column(Integer, nullable=True)  # Self-rated productivity (1-5)

    # Interruptions tracking
    interruption_count = Column(Integer, default=0)
    notes = Column(Text, nullable=True)

    # AI-generated insight for this session
    ai_insight = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="sessions")
