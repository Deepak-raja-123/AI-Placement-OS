from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.schemas.profile import (
    ProfileCreateOrUpdate,
    ProfileResponse,
)
from app.services.profile_service import ProfileService

# Import your existing JWT dependency
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/profile",
    tags=["Profile"],
)


@router.post(
    "",
    response_model=ProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_profile(
    profile: ProfileCreateOrUpdate,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):

    try:
        return await ProfileService.create_profile(
            db=db,
            user_id=current_user.id,
            profile_data=profile,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )


@router.get(
    "",
    response_model=ProfileResponse,
)
async def get_profile(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):

    profile = await ProfileService.get_profile(
        db=db,
        user_id=current_user.id,
    )

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Profile not found",
        )

    return profile


@router.put(
    "",
    response_model=ProfileResponse,
)
async def update_profile(
    profile: ProfileCreateOrUpdate,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):

    try:
        return await ProfileService.update_profile(
            db=db,
            user_id=current_user.id,
            profile_data=profile,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )


@router.delete("")
async def delete_profile(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):

    deleted = await ProfileService.delete_profile(
        db=db,
        user_id=current_user.id,
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Profile not found",
        )

    return {
        "message": "Profile deleted successfully"
    }