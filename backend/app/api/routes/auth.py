# app/api/routes/auth.py

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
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


# ==========================
# Register
# ==========================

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
    Register a new student account.
    """
    return await auth_service.register(db, data)


# ==========================
# OAuth2 Login (Swagger Authorize)
# ==========================

@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_async_db),
):
    """
    OAuth2 compatible login.

    Username = Email
    Password = Password

    Swagger Authorize will automatically call this endpoint.
    """

    login_data = LoginRequest(
        email=form_data.username,
        password=form_data.password,
    )

    return await auth_service.login(
        db=db,
        data=login_data,
    )


# ==========================
# Current User
# ==========================

@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """
    Return currently authenticated user.
    """
    return current_user