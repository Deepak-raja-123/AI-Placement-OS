# app/api/deps.py

from typing import Annotated, Optional

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.core.jwt import decode_access_token
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.models.user import User


# ============================================================
# HTTP Bearer Authentication
# ============================================================

class Http401Bearer(HTTPBearer):
    """
    FastAPI's HTTPBearer returns 403 when the Authorization header
    is missing entirely, and only returns 401 for a malformed one.
    That's inconsistent with our own contract (missing / invalid /
    expired JWT must all be 401) and, on the frontend, a 403 slips
    past the interceptor that clears auth state and redirects to
    /login on 401 — so a logged-out user hitting a protected page
    would see a raw error instead of being sent to /login.
    """

    async def __call__(
        self, request: Request
    ) -> Optional[HTTPAuthorizationCredentials]:
        try:
            return await super().__call__(request)
        except Exception:
            raise UnauthorizedException("Not authenticated.")


bearer_scheme = Http401Bearer(
    auto_error=True
)


# ============================================================
# Get Current User
# ============================================================

async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials,
        Depends(bearer_scheme)
    ],
    db: AsyncSession = Depends(get_async_db),
) -> User:
    """
    Reads the JWT Bearer token from the Authorization header,
    decodes it, and fetches the corresponding user from PostgreSQL.
    """

    # --------------------------------------------------------
    # Get token
    # --------------------------------------------------------

    token = credentials.credentials

    # --------------------------------------------------------
    # Decode JWT
    # --------------------------------------------------------

    payload = decode_access_token(token)

    # --------------------------------------------------------
    # Get user ID from JWT
    # --------------------------------------------------------

    user_id = payload.get("sub")

    if not user_id:
        raise UnauthorizedException(
            "Token payload is missing subject."
        )

    # --------------------------------------------------------
    # Find user in PostgreSQL
    # --------------------------------------------------------

    result = await db.execute(
        select(User).where(User.id == user_id)
    )

    user = result.scalar_one_or_none()

    # --------------------------------------------------------
    # Validate user
    # --------------------------------------------------------

    if not user:
        raise UnauthorizedException(
            "User account not found."
        )

    if not user.is_active:
        raise UnauthorizedException(
            "User account is deactivated."
        )

    return user


# ============================================================
# Get Current Admin User
# ============================================================

async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Ensures that the current user has admin privileges.
    """

    if current_user.role != "admin":
        raise ForbiddenException(
            "Admin privileges required."
        )

    return current_user