import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column, String, Float, Integer, Text, DateTime,
    ForeignKey, Boolean
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.session import Base


def utcnow():
    return datetime.now(timezone.utc)


# ----------------------------------------------------------------------
# USER (linked to Supabase Auth via supabase_user_id)
# ----------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    supabase_user_id = Column(UUID(as_uuid=True), unique=True, nullable=False, index=True)
    email = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    topics = relationship("Topic", back_populates="user", cascade="all, delete-orphan")
    api_keys = relationship("ApiKey", back_populates="user", cascade="all, delete-orphan")


# ----------------------------------------------------------------------
# API KEY (for MCP authentication)
# ----------------------------------------------------------------------
class ApiKey(Base):
    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String, nullable=False)          # e.g. "Claude Desktop"
    key_hash = Column(String, nullable=False, index=True)  # hashed key, never plaintext
    key_prefix = Column(String, nullable=False)     # e.g. "lt_abc123" for display
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    last_used_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="api_keys")


# ----------------------------------------------------------------------
# TOPIC (a thing the user wants to learn)
# ----------------------------------------------------------------------
class Topic(Base):
    __tablename__ = "topics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    title = Column(String, nullable=False)
    domain = Column(String, nullable=True)          # "tech", "academic", "hobby"...
    goal = Column(Text, nullable=True)
    current_level = Column(String, nullable=True)   # "beginner", etc.
    deadline = Column(DateTime(timezone=True), nullable=True)

    source = Column(String, default="user")         # "ai" | "user" | "external_ai"
    percent_completed = Column(Float, default=0.0)  # rolled up from milestones

    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="topics")
    milestones = relationship(
        "Milestone", back_populates="topic",
        cascade="all, delete-orphan", order_by="Milestone.order"
    )


# ----------------------------------------------------------------------
# MILESTONE (a section within a topic)
# ----------------------------------------------------------------------
class Milestone(Base):
    __tablename__ = "milestones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic_id = Column(UUID(as_uuid=True), ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True)

    title = Column(String, nullable=False)
    order = Column(Integer, default=0)
    percent_completed = Column(Float, default=0.0)  # rolled up from lessons

    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    topic = relationship("Topic", back_populates="milestones")
    lessons = relationship(
        "Lesson", back_populates="milestone",
        cascade="all, delete-orphan", order_by="Lesson.order"
    )


# ----------------------------------------------------------------------
# LESSON (the smallest trackable unit)
# ----------------------------------------------------------------------
class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    milestone_id = Column(UUID(as_uuid=True), ForeignKey("milestones.id", ondelete="CASCADE"), nullable=False, index=True)

    title = Column(String, nullable=False)
    order = Column(Integer, default=0)
    percent_completed = Column(Float, default=0.0)  # 0.0 - 1.0  ⭐ the core field
    notes = Column(Text, nullable=True)             # plain text for Phase 1

    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    milestone = relationship("Milestone", back_populates="lessons")