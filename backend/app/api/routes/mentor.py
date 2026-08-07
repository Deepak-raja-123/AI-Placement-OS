# app/api/routes/mentor.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[dict]] = []


@router.post("/chat")
async def chat_with_ai_mentor(
    data: ChatRequest, current_user: User = Depends(get_current_user)
):
    profile = current_user.profile
    dream_company = profile.dream_company if profile else "your target company"
    ai_reply = (
        f"Hi {current_user.full_name}, based on your goal to break into {dream_company}, "
        f"here is my recommendation for '{data.message}': Practice 2 Medium SQL queries today "
        f"and refine your system design basics!"
    )
    return {
        "sender": "ai",
        "reply": ai_reply,
        "suggested_actions": [
            "Practice SQL Queries",
            "Take 10-min Verbal Aptitude Quiz",
            "Generate AI Resume Feedback",
        ],
    }
