import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.analytics import UserAnalyticsLog
from app.models.aptitude import AptitudeAttempt
from app.models.coding import CodingQuestion, UserCodingProgress
from app.models.game import GameResult
from app.models.profile import StudentProfile
from app.models.user import User
from app.schemas.analytics import AnalyticsResponse

router = APIRouter()

@router.get("/user-performance", response_model=AnalyticsResponse)
async def get_user_analytics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    now = datetime.datetime.utcnow()
    monday = (now - datetime.timedelta(days=now.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    sunday = monday + datetime.timedelta(days=7)

    weekly_hours = [0.0] * 7

    aptitude_rows = await db.execute(
        select(AptitudeAttempt.answered_at, AptitudeAttempt.time_taken_seconds).where(
            AptitudeAttempt.user_id == current_user.id,
            AptitudeAttempt.answered_at >= monday,
            AptitudeAttempt.answered_at < sunday,
            AptitudeAttempt.time_taken_seconds > 0,
        )
    )
    for timestamp, duration in aptitude_rows.all():
        day_index = (timestamp.date() - monday.date()).days
        if 0 <= day_index < 7:
            weekly_hours[day_index] += duration / 3600

    game_rows = await db.execute(
        select(GameResult.played_at, GameResult.duration_ms).where(
            GameResult.user_id == current_user.id,
            GameResult.played_at >= monday,
            GameResult.played_at < sunday,
            GameResult.duration_ms > 0,
        )
    )
    for timestamp, duration_ms in game_rows.all():
        day_index = (timestamp.date() - monday.date()).days
        if 0 <= day_index < 7:
            weekly_hours[day_index] += duration_ms / 3_600_000

    solved_rows = await db.execute(
        select(CodingQuestion.difficulty).join(
            UserCodingProgress,
            UserCodingProgress.question_id == CodingQuestion.id,
        ).where(
            UserCodingProgress.user_id == current_user.id,
            UserCodingProgress.status == "solved",
        )
    )
    coding_problems = {"easy": 0, "medium": 0, "hard": 0}
    for (difficulty,) in solved_rows.all():
        normalized = (difficulty or "").lower()
        if normalized in coding_problems:
            coding_problems[normalized] += 1
    coding_problems["total"] = sum(coding_problems.values())

    readiness_rows = await db.execute(
        select(UserAnalyticsLog).where(
            UserAnalyticsLog.user_id == current_user.id,
            UserAnalyticsLog.activity_type == "readiness",
        ).order_by(UserAnalyticsLog.created_at.asc())
    )
    readiness_history = [
        {"date": log.created_at.date().isoformat(), "score": log.readiness_score_on_date}
        for log in readiness_rows.scalars()
    ]

    profile_result = await db.execute(
        select(StudentProfile.overall_readiness_score).where(
            StudentProfile.user_id == current_user.id
        )
    )
    current_readiness = profile_result.scalar_one_or_none() or 0

    return {
        "weekly_study_hours": [
            {"day": day, "hours": round(hours, 2)}
            for day, hours in zip(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"), weekly_hours)
        ],
        "coding_problems": coding_problems,
        "readiness_history": readiness_history,
        "summary": {
            "total_study_hours": round(sum(weekly_hours), 2),
            "total_problems_solved": coding_problems["total"],
            "current_readiness_score": current_readiness,
        },
    }