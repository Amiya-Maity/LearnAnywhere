"""
LearnTracker MCP Server
Exposes learning-tracker tools to AI clients (Claude, etc.)
Authenticates via LEARNTRACKER_API_KEY environment variable.
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# Load .env from project root explicitly
from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

import uuid
from typing import Optional

from mcp.server.fastmcp import FastMCP

from app.db.session import SessionLocal
from app.services import api_key_service, topic_service, milestone_service, lesson_service
from app.schemas.topic import TopicCreate
from app.schemas.milestone import MilestoneCreate
from app.schemas.lesson import LessonCreate, LessonUpdate

# ... rest stays the same ...


# Initialize the MCP server
mcp = FastMCP("LearnTracker", host="0.0.0.0", port=8181)


# ----------------------------------------------------------------------
# Helper: get the authenticated user from the API key env var
# ----------------------------------------------------------------------
def _get_user(db):
    api_key = os.getenv("LEARNTRACKER_API_KEY")
    if not api_key:
        raise ValueError("LEARNTRACKER_API_KEY environment variable not set.")
    user = api_key_service.verify_api_key(db, api_key)
    if user is None:
        raise ValueError("Invalid or inactive API key.")
    return user


# ----------------------------------------------------------------------
# TOOL: List all topics
# ----------------------------------------------------------------------
@mcp.tool()
def list_topics() -> list[dict]:
    """List all of the user's learning topics with their progress."""
    db = SessionLocal()
    try:
        user = _get_user(db)
        topics = topic_service.list_topics(db, user.id)
        return [
            {
                "id": str(t.id),
                "title": t.title,
                "domain": t.domain,
                "goal": t.goal,
                "current_level": t.current_level,
                "percent_completed": t.percent_completed,
                "source": t.source,
            }
            for t in topics
        ]
    finally:
        db.close()


# ----------------------------------------------------------------------
# TOOL: Get a topic's full learning path
# ----------------------------------------------------------------------
@mcp.tool()
def get_topic(topic_id: str) -> dict:
    """Get a single topic with its full learning path (milestones + lessons)."""
    db = SessionLocal()
    try:
        user = _get_user(db)
        topic = topic_service.get_topic(db, user.id, uuid.UUID(topic_id))
        if topic is None:
            return {"error": "Topic not found"}
        return {
            "id": str(topic.id),
            "title": topic.title,
            "percent_completed": topic.percent_completed,
            "milestones": [
                {
                    "id": str(m.id),
                    "title": m.title,
                    "order": m.order,
                    "percent_completed": m.percent_completed,
                    "lessons": [
                        {
                            "id": str(l.id),
                            "title": l.title,
                            "order": l.order,
                            "percent_completed": l.percent_completed,
                            "notes": l.notes,
                        }
                        for l in m.lessons
                    ],
                }
                for m in topic.milestones
            ],
        }
    finally:
        db.close()


# ----------------------------------------------------------------------
# TOOL: Create a topic
# ----------------------------------------------------------------------
@mcp.tool()
def create_topic(
    title: str,
    domain: Optional[str] = None,
    goal: Optional[str] = None,
    current_level: Optional[str] = None,
) -> dict:
    """Create a new learning topic for the user."""
    db = SessionLocal()
    try:
        user = _get_user(db)
        data = TopicCreate(
            title=title, domain=domain, goal=goal, current_level=current_level
        )
        topic = topic_service.create_topic(db, user.id, data, source="external_ai")
        return {"id": str(topic.id), "title": topic.title, "message": "Topic created"}
    finally:
        db.close()


# ----------------------------------------------------------------------
# TOOL: Update a lesson's progress (the most important one!) 📈
# ----------------------------------------------------------------------
@mcp.tool()
def update_lesson_progress(
    lesson_id: str,
    percent_completed: float,
    notes: Optional[str] = None,
) -> dict:
    """
    Update a lesson's completion (0.0 to 1.0) and optionally add notes.
    Progress automatically rolls up to the milestone and topic.
    """
    db = SessionLocal()
    try:
        user = _get_user(db)
        lesson = lesson_service.get_lesson(db, uuid.UUID(lesson_id))
        if lesson is None:
            return {"error": "Lesson not found"}

        # ownership check via topic
        topic = topic_service.get_topic(db, user.id, lesson.milestone.topic_id)
        if topic is None:
            return {"error": "Lesson not found"}

        data = LessonUpdate(percent_completed=percent_completed, notes=notes)
        updated = lesson_service.update_lesson(db, lesson, data)
        return {
            "id": str(updated.id),
            "title": updated.title,
            "percent_completed": updated.percent_completed,
            "message": "Progress updated and rolled up ✅",
        }
    finally:
        db.close()


# ----------------------------------------------------------------------
# Run the server using Streamable HTTP so it can accept requests from outside
# ----------------------------------------------------------------------
if __name__ == "__main__":
    mcp.run("streamable-http")