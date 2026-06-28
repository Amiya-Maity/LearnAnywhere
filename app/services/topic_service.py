import uuid
from typing import List, Optional

from sqlalchemy.orm import Session

from app.db.models import Topic
from app.schemas.topic import TopicCreate, TopicUpdate


def create_topic(db: Session, user_id: uuid.UUID, data: TopicCreate, source: str = "user") -> Topic:
    topic = Topic(
        user_id=user_id,
        title=data.title,
        domain=data.domain,
        goal=data.goal,
        current_level=data.current_level,
        deadline=data.deadline,
        source=source,
        percent_completed=0.0,
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


def list_topics(db: Session, user_id: uuid.UUID) -> List[Topic]:
    return (
        db.query(Topic)
        .filter(Topic.user_id == user_id)
        .order_by(Topic.created_at.desc())
        .all()
    )


def get_topic(db: Session, user_id: uuid.UUID, topic_id: uuid.UUID) -> Optional[Topic]:
    return (
        db.query(Topic)
        .filter(Topic.id == topic_id, Topic.user_id == user_id)
        .first()
    )


def update_topic(db: Session, topic: Topic, data: TopicUpdate) -> Topic:
    update_data = data.model_dump(exclude_unset=True)  # only fields user sent
    for key, value in update_data.items():
        setattr(topic, key, value)
    db.commit()
    db.refresh(topic)
    return topic


def delete_topic(db: Session, topic: Topic) -> None:
    db.delete(topic)  # cascade deletes milestones + lessons
    db.commit()