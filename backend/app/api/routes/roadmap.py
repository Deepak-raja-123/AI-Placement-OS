# app/api/routes/roadmap.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.user import User
from app.models.profile import StudentProfile

router = APIRouter()


class TopicStatusUpdate(BaseModel):
    topic_id: str
    completed: bool


@router.get("/")
async def get_personalized_roadmap(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    result = await db.execute(
        select(StudentProfile).where(StudentProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    return {
        "year": profile.current_year if profile else "Unknown",
        "target_company": profile.dream_company if profile else "Not set",
        "milestones": [
            {
                "id": "m1",
                "title": "Advanced Data Structures & Algorithms",
                "status": "in_progress",
                "topics": [
                    "Binary Search",
                    "Trees & Graphs",
                    "Dynamic Programming",
                    "Tries",
                ],
            },
            {
                "id": "m2",
                "title": "Backend Engineering & System Design",
                "status": "in_progress",
                "topics": [
                    "REST APIs",
                    "PostgreSQL Optimization",
                    "Redis Caching",
                    "System Design Basics",
                ],
            },
            {
                "id": "m3",
                "title": "AI Mock Interviews & HR Drills",
                "status": "upcoming",
                "topics": [
                    "Behavioral STAR Framework",
                    "System Design Mock",
                    "Salary Negotiation",
                ],
            },
        ],
    }


@router.post("/topic/toggle")
async def toggle_topic(
    data: TopicStatusUpdate,
    current_user: User = Depends(get_current_user),
):
    return {
        "message": "Topic status updated",
        "topic_id": data.topic_id,
        "completed": data.completed,
    }
