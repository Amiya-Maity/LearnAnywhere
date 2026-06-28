import uuid
from datetime import datetime
from typing import Optional, List
from app.schemas.milestone import MilestoneResponse
from pydantic import BaseModel, Field


# ---- INPUT: creating a topic ----
class TopicCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    domain: Optional[str] = Field(None, max_length=50)      # "tech", "hobby"...
    goal: Optional[str] = None
    current_level: Optional[str] = Field(None, max_length=50)
    deadline: Optional[datetime] = None


# ---- INPUT: updating a topic (all optional) ----
class TopicUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    domain: Optional[str] = Field(None, max_length=50)
    goal: Optional[str] = None
    current_level: Optional[str] = Field(None, max_length=50)
    deadline: Optional[datetime] = None


# ---- OUTPUT: what we return ----
class TopicResponse(BaseModel):
    id: uuid.UUID
    title: str
    domain: Optional[str]
    goal: Optional[str]
    current_level: Optional[str]
    deadline: Optional[datetime]
    source: str
    percent_completed: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}  # lets it read from SQLAlchemy objects
    
class TopicDetailResponse(TopicResponse):
    """Full topic with nested milestones + lessons."""
    milestones: List[MilestoneResponse] = []

    model_config = {"from_attributes": True}