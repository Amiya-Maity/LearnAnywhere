import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---- INPUT: creating a lesson ----
class LessonCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    order: int = 0
    percent_completed: float = Field(0.0, ge=0.0, le=1.0)  # must be 0.0–1.0
    notes: Optional[str] = None


# ---- INPUT: updating a lesson (the most-used endpoint!) ----
class LessonUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    order: Optional[int] = None
    percent_completed: Optional[float] = Field(None, ge=0.0, le=1.0)
    notes: Optional[str] = None


# ---- OUTPUT ----
class LessonResponse(BaseModel):
    id: uuid.UUID
    milestone_id: uuid.UUID
    title: str
    order: int
    percent_completed: float
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}