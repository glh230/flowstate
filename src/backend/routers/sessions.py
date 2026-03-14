"""Focus sessions router: CRUD + start/end workflow."""
import logging
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.session import FocusSession
from ..models.user import User
from ..schemas.session import (
    FocusSessionCreate,
    FocusSessionResponse,
    FocusSessionUpdate,
    SessionEndRequest,
    SessionStartRequest,
)
from ..services.ai_insights import AIInsightsService
from .users import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/start", response_model=FocusSessionResponse, status_code=status.HTTP_201_CREATED)
def start_session(
    payload: SessionStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start a new focus session."""
    # Check for already-active session
    active = (
        db.query(FocusSession)
        .filter(FocusSession.user_id == current_user.id, FocusSession.ended_at.is_(None))
        .first()
    )
    if active:
        raise HTTPException(status_code=400, detail=f"You already have an active session (id={active.id}). End it first.")

    session = FocusSession(
        user_id=current_user.id,
        title=payload.title,
        session_type=payload.session_type,
        planned_duration_minutes=payload.planned_duration_minutes,
        energy_level=payload.energy_level,
        mood_before=payload.mood_before,
        tags=payload.tags,
        description=payload.description,
        started_at=datetime.utcnow(),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    logger.info(f"Session started: id={session.id} user={current_user.username}")
    return session


@router.post("/{session_id}/end", response_model=FocusSessionResponse)
def end_session(
    session_id: int,
    payload: SessionEndRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """End an active focus session and generate AI insight."""
    session = _get_session_or_404(db, session_id, current_user.id)
    if session.ended_at:
        raise HTTPException(status_code=400, detail="Session already ended")

    now = datetime.utcnow()
    duration = (now - session.started_at).total_seconds() / 60

    session.ended_at = now
    session.actual_duration_minutes = round(duration, 2)
    session.mood_after = payload.mood_after
    session.productivity_rating = payload.productivity_rating
    session.focus_score = payload.focus_score
    session.interruption_count = payload.interruption_count
    session.notes = payload.notes

    # Generate AI insight
    session.ai_insight = AIInsightsService.generate_session_insight(session)

    db.commit()
    db.refresh(session)
    logger.info(f"Session ended: id={session.id} duration={duration:.1f}min")
    return session


@router.get("/active", response_model=Optional[FocusSessionResponse])
def get_active_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the currently active (not yet ended) session, or null."""
    return (
        db.query(FocusSession)
        .filter(FocusSession.user_id == current_user.id, FocusSession.ended_at.is_(None))
        .first()
    )


@router.get("/", response_model=List[FocusSessionResponse])
def list_sessions(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    session_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List user's focus sessions, most recent first."""
    q = db.query(FocusSession).filter(FocusSession.user_id == current_user.id)
    if session_type:
        q = q.filter(FocusSession.session_type == session_type)
    return q.order_by(FocusSession.started_at.desc()).offset(offset).limit(limit).all()


@router.get("/{session_id}", response_model=FocusSessionResponse)
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a single session by ID."""
    return _get_session_or_404(db, session_id, current_user.id)


@router.patch("/{session_id}", response_model=FocusSessionResponse)
def update_session(
    session_id: int,
    payload: FocusSessionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a session (notes, tags, etc.)."""
    session = _get_session_or_404(db, session_id, current_user.id)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(session, field, value)
    db.commit()
    db.refresh(session)
    return session


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a session."""
    session = _get_session_or_404(db, session_id, current_user.id)
    db.delete(session)
    db.commit()


def _get_session_or_404(db: Session, session_id: int, user_id: int) -> FocusSession:
    session = (
        db.query(FocusSession)
        .filter(FocusSession.id == session_id, FocusSession.user_id == user_id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session
