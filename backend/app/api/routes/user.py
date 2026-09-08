# app/api/routes/user.py
import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.profile import ProfileCreateOrUpdate, ProfileResponse
from app.services.user_service import user_service

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's basic account info."""
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_my_profile(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Update the authenticated user's own basic account fields.

    Only the token owner can update their own record — the user_id is taken
    exclusively from the JWT, never from the request body.
    """
    changed = False

    if data.full_name is not None:
        name = data.full_name.strip()
        if len(name) < 2:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="full_name must be at least 2 characters.",
            )
        if len(name) > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="full_name must be 100 characters or fewer.",
            )
        current_user.full_name = name
        changed = True

    if changed:
        current_user.updated_at = datetime.datetime.utcnow()
        await db.commit()
        await db.refresh(current_user)

    return current_user


@router.put("/me/profile", response_model=ProfileResponse)
async def update_profile(
    data: ProfileCreateOrUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Create or update the student academic profile."""
    return await user_service.upsert_profile(db, current_user.id, data)
