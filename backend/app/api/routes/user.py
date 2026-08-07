# app/api/routes/user.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.schemas.profile import ProfileCreateOrUpdate, ProfileResponse
from app.services.user_service import user_service

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's basic account info."""
    return current_user


@router.put("/me/profile", response_model=ProfileResponse)
async def update_profile(
    data: ProfileCreateOrUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Create or update the student academic profile."""
    return await user_service.upsert_profile(db, current_user.id, data)
