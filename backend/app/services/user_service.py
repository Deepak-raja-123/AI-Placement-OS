# app/services/user_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.profile import StudentProfile
from app.schemas.profile import ProfileCreateOrUpdate
from app.utils.helpers import calculate_overall_readiness


class UserService:

    async def upsert_profile(
        self, db: AsyncSession, user_id: str, data: ProfileCreateOrUpdate
    ) -> StudentProfile:
        """Create or update a student's academic profile and recalculate readiness."""
        result = await db.execute(
            select(StudentProfile).where(StudentProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        breakdown = {
            "coding": 80 if data.coding_level == "Advanced" else (65 if data.coding_level == "Intermediate" else 45),
            "communication": 85 if data.english_level == "Advanced" else (60 if data.english_level == "Intermediate" else 40),
            "resume": 90,
            "technical": 75,
            "projects": 70,
            "github": 70 if data.github_url else 40,
            "linkedin": 80 if data.linkedin_url else 40,
            "aptitude": 75 if data.aptitude_level == "Advanced" else (60 if data.aptitude_level == "Intermediate" else 45),
        }
        overall_score = calculate_overall_readiness(breakdown)

        if profile:
            # Update existing profile
            for field, value in data.model_dump(exclude_none=False).items():
                setattr(profile, field, value)
            profile.overall_readiness_score = overall_score
            profile.readiness_breakdown = breakdown
        else:
            # Create new profile
            profile = StudentProfile(
                user_id=user_id,
                overall_readiness_score=overall_score,
                readiness_breakdown=breakdown,
                **data.model_dump(),
            )
            db.add(profile)

        await db.commit()
        await db.refresh(profile)
        return profile


user_service = UserService()
