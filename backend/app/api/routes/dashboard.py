from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/summary")
async def get_dashboard_summary(current_user: User = Depends(get_current_user)):
    return {
        "user_name": current_user.full_name,
        "dream_company": current_user.profile.dream_company if current_user.profile else "Not set",
        "streak_days": 14,
        "xp": 3450,
        "coins": 480,
        "readiness_score": {
            "overall": 74,
            "breakdown": {
                "coding": 80,
                "communication": 61,
                "resume": 92,
                "technical": 70,
                "projects": 75,
                "github": 68,
                "linkedin": 83,
                "aptitude": 65
            },
            "ai_explanations": {
                "coding": "High due to top LeetCode streak, but review Dynamic Programming.",
                "communication": "Low confidence score in recent AI voice interview.",
                "resume": "Excellent ATS compatibility score with strong project keywords."
            }
        },
        "today_tasks": [
            {"id": "1", "title": "Solve 2 Medium Array Questions", "xp": 50, "completed": False},
            {"id": "2", "title": "Quantitative Aptitude Quiz", "xp": 30, "completed": True},
            {"id": "3", "title": "AI Mock Voice Interview Practice", "xp": 40, "completed": False}
        ]
    }