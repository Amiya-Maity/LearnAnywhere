from sqlalchemy.orm import Session

from app.db.models import Milestone, Topic


def recalc_milestone(db: Session, milestone: Milestone) -> None:
    """Recalculate a milestone's % as the average of its lessons."""
    lessons = milestone.lessons
    if not lessons:
        milestone.percent_completed = 0.0
    else:
        total = sum(lesson.percent_completed for lesson in lessons)
        milestone.percent_completed = round(total / len(lessons), 4)
    db.flush()


def recalc_topic(db: Session, topic: Topic) -> None:
    """Recalculate a topic's % as the average of its milestones."""
    milestones = topic.milestones
    if not milestones:
        topic.percent_completed = 0.0
    else:
        total = sum(m.percent_completed for m in milestones)
        topic.percent_completed = round(total / len(milestones), 4)
    db.flush()


def rollup_from_lesson(db: Session, milestone: Milestone) -> None:
    """
    Full rollup chain after a lesson changes:
    lesson -> milestone -> topic
    """
    recalc_milestone(db, milestone)
    recalc_topic(db, milestone.topic)