import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import User
from app.core.security import get_current_user
from app.schemas.lesson import LessonCreate, LessonUpdate, LessonResponse
from app.services import topic_service, milestone_service, lesson_service

router = APIRouter(prefix="/milestones/{milestone_id}/lessons", tags=["Lessons"])


def _get_owned_milestone(db, user, milestone_id):
    """Get milestone and ensure its topic belongs to the user."""
    milestone = milestone_service.get_milestone(db, milestone_id)
    if milestone is None:
        raise HTTPException(status_code=404, detail="Milestone not found")
    # verify ownership via topic
    topic = topic_service.get_topic(db, user.id, milestone.topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Milestone not found")
    return milestone


@router.post("", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
def create_lesson(
    milestone_id: uuid.UUID,
    data: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a lesson to a milestone."""
    milestone = _get_owned_milestone(db, current_user, milestone_id)
    return lesson_service.create_lesson(db, milestone, data)


@router.patch("/{lesson_id}", response_model=LessonResponse)
def update_lesson(
    milestone_id: uuid.UUID,
    lesson_id: uuid.UUID,
    data: LessonUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a lesson (progress, notes, etc.). Triggers % rollup! 📈"""
    _get_owned_milestone(db, current_user, milestone_id)
    lesson = lesson_service.get_lesson(db, lesson_id)
    if lesson is None or lesson.milestone_id != milestone_id:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson_service.update_lesson(db, lesson, data)


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lesson(
    milestone_id: uuid.UUID,
    lesson_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a lesson (triggers % rollup)."""
    _get_owned_milestone(db, current_user, milestone_id)
    lesson = lesson_service.get_lesson(db, lesson_id)
    if lesson is None or lesson.milestone_id != milestone_id:
        raise HTTPException(status_code=404, detail="Lesson not found")
    lesson_service.delete_lesson(db, lesson)
    return None