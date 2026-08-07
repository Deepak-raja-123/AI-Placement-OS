from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/daily-quiz")
async def get_daily_aptitude_quiz(current_user: User = Depends(get_current_user)):
    return {
        "quiz_id": "apt_q_101",
        "questions": [
            {
                "id": "1",
                "category": "Quantitative",
                "question": "A train running at the speed of 60 km/hr crosses a pole in 9 seconds. What is the length of the train?",
                "options": ["120 metres", "150 metres", "324 metres", "180 metres"]
            },
            {
                "id": "2",
                "category": "Logical Reasoning",
                "question": "Scythe : Reaper :: Sword : ?",
                "options": ["Soldier", "Surgeon", "Warrior", "Knight"]
            }
        ]
    }