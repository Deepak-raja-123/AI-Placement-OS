from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.user import User

from app.schemas.dashboard import DashboardSummaryResponse
from app.services.dashboard_service import dashboard_service

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


# ==========================================
# Protected Dashboard
# ==========================================

@router.get(
    "/summary",
    response_model=DashboardSummaryResponse,
)
async def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):

    dashboard = await dashboard_service.get_dashboard(
        db=db,
        user_id=current_user.id,
    )

    if dashboard is None:
        raise HTTPException(
            status_code=404,
            detail="Dashboard not found",
        )

    return dashboard