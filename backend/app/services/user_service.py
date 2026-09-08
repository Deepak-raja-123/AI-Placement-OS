# app/services/user_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.profile import StudentProfile
from app.models.analytics import UserAnalyticsLog
from app.schemas.profile import ProfileCreateOrUpdate
from app.utils.helpers import build_profile_readiness_breakdown, calculate_overall_readiness


class UserService:

    async def upsert_profile(
        self, db: AsyncSession, user_id: str, data: ProfileCreateOrUpdate
    ) -> StudentProfile:
        """Create or update a student's academic profile and recalculate readiness."""
        result = await db.execute(
            select(StudentProfile).where(StudentProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        breakdown = build_profile_readiness_breakdown(data)
        overall_score = calculate_overall_readiness(breakdown)

        if profile:
            previous_score = profile.overall_readiness_score
            # Update existing profile
            for field, value in data.model_dump(exclude_none=False).items():
                setattr(profile, field, value)
            profile.overall_readiness_score = overall_score
            profile.readiness_breakdown = breakdown
            score_changed = previous_score != overall_score
        else:
            # Create new profile
            profile = StudentProfile(
                user_id=user_id,
                overall_readiness_score=overall_score,
                readiness_breakdown=breakdown,
                **data.model_dump(),
            )
            db.add(profile)
            score_changed = True

        if score_changed:
            db.add(UserAnalyticsLog(
                user_id=user_id,
                activity_type="readiness",
                readiness_score_on_date=overall_score,
            ))

        await db.commit()
        await db.refresh(profile)
        return profile


user_service = UserService()
