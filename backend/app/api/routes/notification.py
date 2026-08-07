# app/api/routes/notification.py
from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/")
async def get_notifications(current_user: User = Depends(get_current_user)):
    return {
        "notifications": [
            {
                "id": "notif_1",
                "title": "Daily Streak Maintained!",
                "message": "You completed 14 days streak! Keep going.",
                "read": False,
            },
            {
                "id": "notif_2",
                "title": "New Off-Campus Drive",
                "message": "Zoho active drive registration closing in 2 days.",
                "read": True,
            },
        ]
    }
