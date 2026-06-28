import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import User
from app.core.security import get_current_user
from app.schemas.milestone import MilestoneCreate, MilestoneUpdate, MilestoneResponse
from app.services import topic_service, milestone_service

router = APIRouter(prefix="/topics/{topic_id}/milestones", tags=["Milestones"])


def _get_owned_topic(db, user, topic_id):
    """Helper: get topic and ensure it belongs to the user."""
    topic = topic_service.get_topic(db, user.id, topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found")
    return topic


@router.post("", response_model=MilestoneResponse, status_code=status.HTTP_201_CREATED)
def create_milestone(
    topic_id: uuid.UUID,
    data: MilestoneCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a milestone to a topic."""
    topic = _get_owned_topic(db, current_user, topic_id)
    return milestone_service.create_milestone(db, topic, data)


@router.patch("/{milestone_id}", response_model=MilestoneResponse)
def update_milestone(
    topic_id: uuid.UUID,
    milestone_id: uuid.UUID,
    data: MilestoneUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a milestone."""
    _get_owned_topic(db, current_user, topic_id)
    milestone = milestone_service.get_milestone(db, milestone_id)
    if milestone is None or milestone.topic_id != topic_id:
        raise HTTPException(status_code=404, detail="Milestone not found")
    return milestone_service.update_milestone(db, milestone, data)


@router.delete("/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_milestone(
    topic_id: uuid.UUID,
    milestone_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a milestone (and its lessons)."""
    _get_owned_topic(db, current_user, topic_id)
    milestone = milestone_service.get_milestone(db, milestone_id)
    if milestone is None or milestone.topic_id != topic_id:
        raise HTTPException(status_code=404, detail="Milestone not found")
    milestone_service.delete_milestone(db, milestone)
    return None