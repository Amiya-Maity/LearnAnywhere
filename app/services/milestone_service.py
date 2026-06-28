import uuid
from typing import List, Optional

from sqlalchemy.orm import Session

from app.db.models import Milestone, Topic
from app.schemas.milestone import MilestoneCreate, MilestoneUpdate
from app.services.rollup import recalc_topic


def create_milestone(db: Session, topic: Topic, data: MilestoneCreate) -> Milestone:
    milestone = Milestone(
        topic_id=topic.id,
        title=data.title,
        order=data.order,
        percent_completed=0.0,
    )
    db.add(milestone)
    db.flush()
    recalc_topic(db, topic)  # new milestone affects topic %
    db.commit()
    db.refresh(milestone)
    return milestone


def get_milestone(db: Session, milestone_id: uuid.UUID) -> Optional[Milestone]:
    return db.query(Milestone).filter(Milestone.id == milestone_id).first()


def update_milestone(db: Session, milestone: Milestone, data: MilestoneUpdate) -> Milestone:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(milestone, key, value)
    db.commit()
    db.refresh(milestone)
    return milestone


def delete_milestone(db: Session, milestone: Milestone) -> None:
    topic = milestone.topic
    db.delete(milestone)
    db.flush()
    recalc_topic(db, topic)  # removing milestone affects topic %
    db.commit()