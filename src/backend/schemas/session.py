"""Focus session Pydantic schemas."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator


class SessionStartRequest(BaseModel):
    title: str
    session_type: str = "deep_work"
    planned_duration_minutes: int = 25
    energy_level: Optional[int] = None
    mood_before: Optional[int] = None
    tags: str = ""
    description: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Title cannot be empty")
        return v.strip()[:200]

    @field_validator("planned_duration_minutes")
    @classmethod
    def valid_duration(cls, v: int) -> int:
        if not 1 <= v <= 480:
            raise ValueError("Duration must be 1-480 minutes")
        return v

    @field_validator("energy_level", "mood_before")
    @classmethod
    def valid_rating(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and not 1 <= v <= 5:
            raise ValueError("Rating must be 1-5")
        return v


class SessionEndRequest(BaseModel):
    mood_after: Optional[int] = None
    productivity_rating: Optional[int] = None
    focus_score: Optional[float] = None
    interruption_count: int = 0
    notes: Optional[str] = None

    @field_validator("mood_after", "productivity_rating")
    @classmethod
    def valid_rating(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and not 1 <= v <= 5:
            raise ValueError("Rating must be 1-5")
        return v

    @field_validator("focus_score")
    @classmethod
    def valid_focus(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not 0.0 <= v <= 5.0:
            raise ValueError("Focus score must be 0.0-5.0")
        return v


class FocusSessionCreate(BaseModel):
    title: str
    session_type: str = "deep_work"
    planned_duration_minutes: int = 25
    energy_level: Optional[int] = None
    mood_before: Optional[int] = None
    mood_after: Optional[int] = None
    productivity_rating: Optional[int] = None
    focus_score: Optional[float] = None
    interruption_count: int = 0
    tags: str = ""
    description: Optional[str] = None
    notes: Optional[str] = None


class FocusSessionUpdate(BaseModel):
    title: Optional[str] = None
    notes: Optional[str] = None
    mood_after: Optional[int] = None
    productivity_rating: Optional[int] = None
    focus_score: Optional[float] = None
    interruption_count: Optional[int] = None
    tags: Optional[str] = None


class FocusSessionResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: Optional[str]
    session_type: str
    tags: str
    started_at: datetime
    ended_at: Optional[datetime]
    planned_duration_minutes: int
    actual_duration_minutes: Optional[float]
    focus_score: Optional[float]
    energy_level: Optional[int]
    mood_before: Optional[int]
    mood_after: Optional[int]
    productivity_rating: Optional[int]
    interruption_count: int
    notes: Optional[str]
    ai_insight: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
