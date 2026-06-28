import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.db.models import Lesson, Milestone
from app.schemas.lesson import LessonCreate, LessonUpdate
from app.services.rollup import rollup_from_lesson


def create_lesson(db: Session, milestone: Milestone, data: LessonCreate) -> Lesson:
    lesson = Lesson(
        milestone_id=milestone.id,
        title=data.title,
        order=data.order,
        percent_completed=data.percent_completed,
        notes=data.notes,
    )
    db.add(lesson)
    db.flush()
    rollup_from_lesson(db, milestone)  # 📈 cascade up
    db.commit()
    db.refresh(lesson)
    return lesson


def get_lesson(db: Session, lesson_id: uuid.UUID) -> Optional[Lesson]:
    return db.query(Lesson).filter(Lesson.id == lesson_id).first()


def update_lesson(db: Session, lesson: Lesson, data: LessonUpdate) -> Lesson:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(lesson, key, value)
    db.flush()

    # If progress changed, roll up the percentages 📈
    if "percent_completed" in update_data:
        rollup_from_lesson(db, lesson.milestone)

    db.commit()
    db.refresh(lesson)
    return lesson


def delete_lesson(db: Session, lesson: Lesson) -> None:
    milestone = lesson.milestone
    db.delete(lesson)
    db.flush()
    rollup_from_lesson(db, milestone)  # removing lesson affects %
    db.commit()