"""Server-owned professional profile matching challenge."""
from __future__ import annotations

import datetime
import hashlib
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.connections import ConnectionsDailyCompletion
from app.models.game import GameResult
from app.models.user import User

router = APIRouter(prefix="/connections", tags=["Connections"])

PROFILE_BANK: list[dict[str, Any]] = [
    {"id": "maya", "name": "Maya Shah", "role": "Frontend Engineer", "skills": ["React", "TypeScript", "Accessibility"], "industry": "SaaS", "location": "Bengaluru", "career_goal": "Build inclusive developer tools", "recommended": True},
    {"id": "noah", "name": "Noah Williams", "role": "Data Analyst", "skills": ["SQL", "Python", "Tableau"], "industry": "FinTech", "location": "London", "career_goal": "Turn product data into decisions", "recommended": False},
    {"id": "priya", "name": "Priya Menon", "role": "Product Designer", "skills": ["Figma", "Research", "Design systems"], "industry": "SaaS", "location": "Chennai", "career_goal": "Shape human-centered products", "recommended": True},
    {"id": "leo", "name": "Leo Martin", "role": "Cloud Engineer", "skills": ["AWS", "Terraform", "Kubernetes"], "industry": "Infrastructure", "location": "Berlin", "career_goal": "Scale reliable platforms", "recommended": False},
    {"id": "aisha", "name": "Aisha Okafor", "role": "Talent Partner", "skills": ["Hiring", "Employer branding", "Coaching"], "industry": "Technology", "location": "Lagos", "career_goal": "Help early-career talent grow", "recommended": True},
    {"id": "ethan", "name": "Ethan Cole", "role": "Backend Developer", "skills": ["Python", "FastAPI", "PostgreSQL"], "industry": "HealthTech", "location": "Toronto", "career_goal": "Design dependable APIs", "recommended": False},
]
MAX_SCORE = 100
XP_CAP = 75


def _challenge_for_date(date: datetime.date) -> tuple[str, list[dict[str, Any]]]:
    digest = hashlib.sha256(date.isoformat().encode()).hexdigest()
    offset = int(digest[:8], 16) % len(PROFILE_BANK)
    profiles = PROFILE_BANK[offset:] + PROFILE_BANK[:offset]
    return f"connection-challenge-{date.isoformat()}", profiles


class CompletionPayload(BaseModel):
    challenge_id: str = Field(min_length=10, max_length=64)
    selected_profile_ids: list[str] = Field(min_length=0, max_length=6)
    duration_seconds: int = Field(ge=0, le=7200)
    attempt_id: str = Field(min_length=8, max_length=64)


@router.get("/today")
async def get_today_challenge(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_async_db)):
    today = datetime.date.today()
    challenge_id, profiles = _challenge_for_date(today)
    existing = await db.scalar(select(ConnectionsDailyCompletion).where(ConnectionsDailyCompletion.user_id == current_user.id, ConnectionsDailyCompletion.challenge_date == today))
    result = None if existing is None else {"score": existing.score, "mistakes": existing.mistakes, "duration_seconds": existing.duration_seconds, "xp_earned": existing.xp_earned, "is_perfect": existing.is_perfect, "won": existing.won, "completed_at": existing.completed_at.isoformat()}
    return {"challenge_id": challenge_id, "challenge_date": today.isoformat(), "prompt": "Which three people are most relevant to your goal of building inclusive SaaS developer tools?", "profiles": [{key: value for key, value in profile.items() if key != "recommended"} for profile in profiles], "already_completed": existing is not None, "result": result}


@router.post("/complete")
async def complete_challenge(payload: CompletionPayload, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_async_db)):
    today = datetime.date.today()
    challenge_id, profiles = _challenge_for_date(today)
    if payload.challenge_id != challenge_id:
        raise HTTPException(status_code=400, detail="Challenge ID does not match today's challenge.")
    existing = await db.scalar(select(ConnectionsDailyCompletion).where(ConnectionsDailyCompletion.user_id == current_user.id, ConnectionsDailyCompletion.challenge_date == today))
    if existing is not None:
        return {"duplicate": True, "score": existing.score, "accuracy": existing.score, "correct_answers": 3 if existing.won else 0, "wrong_answers": existing.mistakes, "xp_earned": 0, "total_xp": current_user.xp, "won": existing.won}

    expected = {profile["id"] for profile in profiles if profile["recommended"]}
    selected = set(payload.selected_profile_ids)
    if len(selected) != len(payload.selected_profile_ids) or not selected.issubset({p["id"] for p in profiles}):
        raise HTTPException(status_code=400, detail="Invalid profile selection.")
    correct = len(selected & expected)
    wrong = len(selected - expected) + len(expected - selected)
    score = round((correct / len(expected)) * MAX_SCORE)
    xp_earned = round((correct / len(expected)) * XP_CAP)
    won = correct == len(expected) and not (selected - expected)
    completion = ConnectionsDailyCompletion(user_id=current_user.id, puzzle_id=payload.challenge_id, challenge_date=today, score=score, mistakes=wrong, duration_seconds=payload.duration_seconds, xp_earned=xp_earned, is_perfect=won, won=won, completed_at=datetime.datetime.utcnow())
    db.add(completion)
    db.add(GameResult(user_id=current_user.id, game_type="connections", score=score, max_score=MAX_SCORE, xp_earned=xp_earned, duration_ms=payload.duration_seconds * 1000, attempt_id=payload.attempt_id, played_at=datetime.datetime.utcnow()))
    current_user.xp += xp_earned
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        duplicate = await db.scalar(select(GameResult).where(GameResult.user_id == current_user.id, GameResult.attempt_id == payload.attempt_id))
        if duplicate is None:
            raise
        return {"duplicate": True, "score": duplicate.score, "accuracy": duplicate.score, "correct_answers": 0, "wrong_answers": 0, "xp_earned": 0, "total_xp": current_user.xp, "won": True}
    return {"duplicate": False, "score": score, "accuracy": score, "correct_answers": correct, "wrong_answers": wrong, "xp_earned": xp_earned, "total_xp": current_user.xp, "won": won}


@router.get("/history")
async def get_history(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(ConnectionsDailyCompletion).where(ConnectionsDailyCompletion.user_id == current_user.id).order_by(desc(ConnectionsDailyCompletion.challenge_date)))
    return [{"id": row.id, "challenge_id": row.puzzle_id, "challenge_date": row.challenge_date.isoformat(), "score": row.score, "mistakes": row.mistakes, "duration_seconds": row.duration_seconds, "xp_earned": row.xp_earned, "is_perfect": row.is_perfect, "won": row.won, "completed_at": row.completed_at.isoformat()} for row in result.scalars().all()]


@router.get("/leaderboard")
async def get_leaderboard(db: AsyncSession = Depends(get_async_db)):
    today = datetime.date.today()
    result = await db.execute(select(User.full_name, ConnectionsDailyCompletion).join(ConnectionsDailyCompletion, ConnectionsDailyCompletion.user_id == User.id).where(ConnectionsDailyCompletion.challenge_date == today).order_by(desc(ConnectionsDailyCompletion.score), ConnectionsDailyCompletion.duration_seconds).limit(20))
    return [{"rank": rank, "user_name": name, "score": row.score, "mistakes": row.mistakes, "duration_seconds": row.duration_seconds, "xp_earned": row.xp_earned, "is_perfect": row.is_perfect, "won": row.won} for rank, (name, row) in enumerate(result.all(), 1)]
