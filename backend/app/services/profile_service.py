from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.profile import StudentProfile
from app.models.analytics import UserAnalyticsLog
from app.models.user import User
from app.schemas.profile import ProfileCreateOrUpdate
from app.utils.helpers import build_profile_readiness_breakdown, calculate_overall_readiness


class ProfileService:

    @staticmethod
    async def get_profile(
        db: AsyncSession,
        user_id: str
    ) -> StudentProfile | None:

        result = await db.execute(
            select(StudentProfile).where(
                StudentProfile.user_id == user_id
            )
        )

        return result.scalar_one_or_none()

    @staticmethod
    async def create_profile(
        db: AsyncSession,
        user_id: str,
        profile_data: ProfileCreateOrUpdate
    ) -> StudentProfile:

        existing = await ProfileService.get_profile(
            db,
            user_id
        )

        if existing:
            raise ValueError("Profile already exists.")

        profile = StudentProfile(
            user_id=user_id,
            overall_readiness_score=calculate_overall_readiness(
                build_profile_readiness_breakdown(profile_data)
            ),
            readiness_breakdown=build_profile_readiness_breakdown(profile_data),

            college=profile_data.college,
            degree=profile_data.degree,
            department=profile_data.department,
            current_year=profile_data.current_year,
            cgpa=profile_data.cgpa,
            backlogs=profile_data.backlogs,

            programming_languages=profile_data.programming_languages,
            technologies=profile_data.technologies,
            known_skills=profile_data.known_skills,

            dream_company=profile_data.dream_company,
            dream_package=profile_data.dream_package,
            available_daily_hours=profile_data.available_daily_hours,

            coding_level=profile_data.coding_level,
            english_level=profile_data.english_level,
            aptitude_level=profile_data.aptitude_level,

            github_url=profile_data.github_url,
            linkedin_url=profile_data.linkedin_url,
            portfolio_url=profile_data.portfolio_url,
        )

        db.add(profile)
        db.add(UserAnalyticsLog(
            user_id=user_id,
            activity_type="readiness",
            readiness_score_on_date=profile.overall_readiness_score,
        ))

        await db.commit()
        await db.refresh(profile)

        return profile

    @staticmethod
    async def update_profile(
        db: AsyncSession,
        user_id: str,
        profile_data: ProfileCreateOrUpdate
    ) -> StudentProfile:

        profile = await ProfileService.get_profile(
            db,
            user_id
        )

        if profile is None:
            raise ValueError("Profile not found.")

        breakdown = build_profile_readiness_breakdown(profile_data)
        overall_score = calculate_overall_readiness(breakdown)
        previous_score = profile.overall_readiness_score

        profile.college = profile_data.college
        profile.degree = profile_data.degree
        profile.department = profile_data.department
        profile.current_year = profile_data.current_year
        profile.cgpa = profile_data.cgpa
        profile.backlogs = profile_data.backlogs

        profile.programming_languages = profile_data.programming_languages
        profile.technologies = profile_data.technologies
        profile.known_skills = profile_data.known_skills

        profile.dream_company = profile_data.dream_company
        profile.dream_package = profile_data.dream_package
        profile.available_daily_hours = profile_data.available_daily_hours

        profile.coding_level = profile_data.coding_level
        profile.english_level = profile_data.english_level
        profile.aptitude_level = profile_data.aptitude_level

        profile.github_url = profile_data.github_url
        profile.linkedin_url = profile_data.linkedin_url
        profile.portfolio_url = profile_data.portfolio_url
        profile.overall_readiness_score = overall_score
        profile.readiness_breakdown = breakdown

        if previous_score != overall_score:
            db.add(UserAnalyticsLog(
                user_id=user_id,
                activity_type="readiness",
                readiness_score_on_date=overall_score,
            ))

        await db.commit()
        await db.refresh(profile)

        return profile

    @staticmethod
    async def delete_profile(
        db: AsyncSession,
        user_id: str
    ) -> bool:

        profile = await ProfileService.get_profile(
            db,
            user_id
        )

        if profile is None:
            return False

        await db.delete(profile)
        await db.commit()

        return True