# app/services/auth_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.core.security import get_password_hash, verify_password
from app.core.jwt import create_access_token
from app.core.exceptions import UnauthorizedException, AppException
from fastapi import status


class AuthService:

    async def register(
        self, db: AsyncSession, data: RegisterRequest
    ) -> TokenResponse:
        # Check if email already exists
        result = await db.execute(select(User).where(User.email == data.email))
        existing = result.scalar_one_or_none()
        if existing:
            raise AppException(
                message="An account with this email already exists.",
                status_code=status.HTTP_409_CONFLICT,
            )

        user = User(
            email=data.email,
            full_name=data.full_name,
            hashed_password=get_password_hash(data.password),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        token = create_access_token(
            subject=user.id,
            extra_data={"email": user.email, "role": user.role},
        )
        return TokenResponse(access_token=token, token_type="bearer", user_id=user.id)

    async def login(
        self, db: AsyncSession, data: LoginRequest
    ) -> TokenResponse:
        result = await db.execute(select(User).where(User.email == data.email))
        user = result.scalar_one_or_none()

        if not user or not verify_password(data.password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password.")

        if not user.is_active:
            raise UnauthorizedException("This account has been deactivated.")

        token = create_access_token(
            subject=user.id,
            extra_data={"email": user.email, "role": user.role},
        )
        return TokenResponse(access_token=token, token_type="bearer", user_id=user.id)

    async def get_user_by_id(self, db: AsyncSession, user_id: str) -> User:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            from app.core.exceptions import NotFoundException
            raise NotFoundException("User not found.")
        return user


auth_service = AuthService()
