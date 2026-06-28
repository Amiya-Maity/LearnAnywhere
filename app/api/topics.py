import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import User
from app.core.security import get_current_user
from app.schemas.topic import (
    TopicCreate, TopicUpdate, TopicResponse, TopicDetailResponse
)
from app.services import topic_service

router = APIRouter(prefix="/topics", tags=["Topics"])


@router.post("", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
def create_topic(
    data: TopicCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new topic to learn."""
    return topic_service.create_topic(db, current_user.id, data, source="user")


@router.get("", response_model=List[TopicResponse])
def list_topics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all of the current user's topics."""
    return topic_service.list_topics(db, current_user.id)


@router.get("/{topic_id}", response_model=TopicDetailResponse)
def get_topic(
    topic_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single topic with its full learning path (milestones + lessons)."""
    topic = topic_service.get_topic(db, current_user.id, topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found")
    return topic


@router.patch("/{topic_id}", response_model=TopicResponse)
def update_topic(
    topic_id: uuid.UUID,
    data: TopicUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a topic's details."""
    topic = topic_service.get_topic(db, current_user.id, topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found")
    return topic_service.update_topic(db, topic, data)


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_topic(
    topic_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a topic (and all its milestones + lessons)."""
    topic = topic_service.get_topic(db, current_user.id, topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found")
    topic_service.delete_topic(db, topic)
    return None