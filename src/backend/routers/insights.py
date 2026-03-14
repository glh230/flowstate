"""Insights router: AI-powered productivity recommendations."""
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.insights import HourlyPattern, InsightResponse
from ..services.ai_insights import AIInsightsService
from .users import get_current_user

router = APIRouter()


@router.get("/weekly", response_model=List[InsightResponse])
def get_weekly_insights(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get AI-generated weekly insights for the current user."""
    return AIInsightsService.get_weekly_insights(
        db, current_user.id, current_user.daily_goal_minutes
    )


@router.get("/hourly-patterns", response_model=List[HourlyPattern])
def get_hourly_patterns(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get focus score patterns by hour of day."""
    return AIInsightsService.get_hourly_patterns(db, current_user.id)
