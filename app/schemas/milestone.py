import uuid
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.schemas.lesson import LessonResponse


# ---- INPUT ----
class MilestoneCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    order: int = 0


class MilestoneUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    order: Optional[int] = None


# ---- OUTPUT (includes nested lessons) ----
class MilestoneResponse(BaseModel):
    id: uuid.UUID
    topic_id: uuid.UUID
    title: str
    order: int
    percent_completed: float
    lessons: List[LessonResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}