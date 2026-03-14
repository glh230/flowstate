"""User Pydantic schemas."""
import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    timezone: str = "UTC"
    daily_goal_minutes: int = 240

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not re.match(r"^[a-zA-Z0-9_-]{3,50}$", v):
            raise ValueError("Username must be 3-50 chars, alphanumeric/underscore/dash only")
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @field_validator("daily_goal_minutes")
    @classmethod
    def valid_goal(cls, v: int) -> int:
        if not 30 <= v <= 720:
            raise ValueError("Daily goal must be between 30 and 720 minutes")
        return v


class UserUpdate(BaseModel):
    timezone: Optional[str] = None
    daily_goal_minutes: Optional[int] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    timezone: str
    daily_goal_minutes: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
