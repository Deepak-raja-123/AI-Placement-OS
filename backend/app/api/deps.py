# app/api/deps.py
from typing import AsyncGenerator
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_async_db
from app.core.jwt import decode_access_token
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_async_db),
) -> User:
    """
    Decodes the JWT, fetches the User row from PostgreSQL.
    Raises 401 if token is invalid or user not found.
    """
    payload = decode_access_token(token)  # raises UnauthorizedException on failure
    user_id: str = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token payload is missing subject.")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise UnauthorizedException("User account not found.")
    if not user.is_active:
        raise UnauthorizedException("User account is deactivated.")

    return user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Ensures the caller has admin role."""
    if current_user.role != "admin":
        raise ForbiddenException("Admin privileges required.")
    return current_user
