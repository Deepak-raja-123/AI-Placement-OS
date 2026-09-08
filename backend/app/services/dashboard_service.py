from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.profile import StudentProfile


class DashboardService:

    @staticmethod
    async def get_dashboard(
        db: AsyncSession,
        user_id: str,
    ):

        # --------------------------
        # Get User
        # --------------------------
        user_result = await db.execute(
            select(User).where(User.id == user_id)
        )

        user = user_result.scalar_one_or_none()

        if user is None:
            return None

        # --------------------------
        # Get Student Profile
        # --------------------------
        profile_result = await db.execute(
            select(StudentProfile).where(
                StudentProfile.user_id == user_id
            )
        )

        profile = profile_result.scalar_one_or_none()

        # --------------------------
        # Default values
        # --------------------------

        dream_company = ""
        dream_package = ""
        readiness = 0
        breakdown = {}

        if profile:

            dream_company = profile.dream_company

            dream_package = profile.dream_package

            readiness = profile.overall_readiness_score

            breakdown = profile.readiness_breakdown or {}

        # --------------------------
        # Temporary Daily Tasks
        # --------------------------

        today_tasks = [

            {
                "id": "1",
                "title": "Solve 2 LeetCode Medium Problems",
                "category": "Coding",
                "duration_minutes": 45,
                "completed": False,
                "xp_reward": 50,
            },

            {
                "id": "2",
                "title": "Practice Aptitude Quiz",
                "category": "Aptitude",
                "duration_minutes": 20,
                "completed": False,
                "xp_reward": 30,
            },

            {
                "id": "3",
                "title": "AI Mock Interview",
                "category": "Interview",
                "duration_minutes": 30,
                "completed": False,
                "xp_reward": 40,
            },
        ]

        # --------------------------
        # Response
        # --------------------------

        return {

            "user_name": user.full_name,

            "dream_company": dream_company,

            "dream_package": dream_package,

            "streak_days": user.streak_days,

            "xp": user.xp,

            "coins": user.coins,

            "overall_readiness": readiness,

            "breakdown": breakdown,

            "today_tasks": today_tasks,
        }


dashboard_service = DashboardService()