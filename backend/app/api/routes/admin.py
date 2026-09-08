from fastapi import APIRouter, Depends
from app.api.deps import get_current_admin_user
from app.models.user import User

router = APIRouter()

@router.get("/metrics")
async def get_admin_system_metrics(admin: User = Depends(get_current_admin_user)):
    return {
        "total_students": 14200,
        "active_students_today": 3150,
        "mock_interviews_conducted": 8900,
        "average_readiness_score": 68,
        "shadow": True
    }