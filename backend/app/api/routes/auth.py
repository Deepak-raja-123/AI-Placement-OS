# app/api/routes/auth.py
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth_service import auth_service

router = APIRouter()


# ============================================================
# Register
# POST /api/v1/auth/register
# Content-Type: application/json
# ============================================================

@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201,
    summary="Register a new student account",
)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Register a new student account.

    Request body (JSON):
    {
        "full_name": "Alex Vance",
        "email": "alex@university.edu",
        "password": "Secret123"
    }
    """
    return await auth_service.register(db=db, data=data)


# ============================================================
# Login — OAuth2 Password Flow (form data)
# POST /api/v1/auth/login
# Content-Type: application/x-www-form-urlencoded
#
# Swagger Authorize form sends:
#   grant_type=password
#   username=<email>
#   password=<password>
#   scope=
#   client_id=
#   client_secret=
#
# OAuth2PasswordRequestForm maps `username` field as the
# email credential. This is the standard FastAPI OAuth2 flow.
# ============================================================

@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login with email and password (OAuth2 form)",
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Authenticate and receive a JWT access token.

    Send as form data (application/x-www-form-urlencoded):
    - **username**: your registered email address
    - **password**: your password

    Returns a Bearer token to use in the Authorization header.
    """
    # OAuth2PasswordRequestForm uses `username` as the field name.
    # Our system uses email as the username identifier.
    data = LoginRequest(email=form_data.username, password=form_data.password)
    return await auth_service.login(db=db, data=data)


# ============================================================
# Login — JSON body (for frontend/mobile clients)
# POST /api/v1/auth/login-json
# Content-Type: application/json
# ============================================================

@router.post(
    "/login-json",
    response_model=TokenResponse,
    summary="Login with email and password (JSON body)",
)
async def login_json(
    data: LoginRequest,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Authenticate using a JSON request body.

    Request body:
    {
        "email": "alex@university.edu",
        "password": "Secret123"
    }

    Returns a Bearer token to use in the Authorization header.
    """
    return await auth_service.login(db=db, data=data)


# ============================================================
# Current User
# GET /api/v1/auth/me
# Authorization: Bearer <token>
# ============================================================

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the currently authenticated user",
)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """
    Returns the currently logged-in user's account details.
    Requires a valid Bearer token.
    """
    return current_user
