from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.api.deps import get_current_user

from app.models.user import User

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
)

from app.schemas.user import UserResponse

from app.services.auth_service import auth_service

router = APIRouter()


# ==========================================
# Register
# ==========================================

@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201,
)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Register a new user.
    """
    return await auth_service.register(
        db=db,
        data=data,
    )


# ==========================================
# Login (JSON Request)
# ==========================================

@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Login using JSON request body.

    Example:
    {
        "email": "deepakraja@gmail.com",
        "password": "Deepak@123"
    }
    """
    return await auth_service.login(
        db=db,
        data=data,
    )


# ==========================================
# Current User
# ==========================================

@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """
    Get logged in user.
    """
    return current_user