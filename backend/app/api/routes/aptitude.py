from typing import Any, List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.aptitude import AptitudeAttempt
from app.models.user import User
from app.services.aptitude_service import aptitude_service
from app.services.aptitude_hint_service import aptitude_hint_service

router = APIRouter()


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class HintRequest(BaseModel):
    question: str = Field(min_length=5, max_length=800)
    options: List[str] = Field(min_length=2, max_length=4)
    category: str = Field(default="Aptitude", max_length=100)
    difficulty: Optional[str] = Field(default=None, max_length=20)
    selected_answer: Optional[str] = Field(default=None, max_length=200)


class SaveAptitudeAnswerRequest(BaseModel):
    """Request to save an answered aptitude question."""
    quiz_id: str = Field(min_length=1, max_length=128)
    question_id: str = Field(min_length=1, max_length=36)
    question: str = Field(min_length=1, max_length=2000)
    category: str = Field(min_length=1, max_length=50)
    topic: Optional[str] = Field(default=None, max_length=100)
    difficulty: Optional[str] = Field(default=None, max_length=20)
    selected_answer: str = Field(min_length=1, max_length=255)
    correct_answer: str = Field(min_length=1, max_length=255)
    is_correct: bool
    time_taken_seconds: Optional[int] = Field(default=None, ge=0)


class SaveAptitudeAnswerResponse(BaseModel):
    """Response after saving an answer."""
    id: str
    quiz_id: str
    question_id: str
    is_correct: bool
    saved: bool


class AptitudeHistoryItem(BaseModel):
    """Single item in aptitude history."""
    id: str
    question_id: str
    question: Optional[str]
    category: Optional[str]
    topic: Optional[str]
    difficulty: Optional[str]
    selected_answer: str
    correct_answer: str
    is_correct: bool
    time_taken_seconds: Optional[int]
    answered_at: Optional[datetime]
    created_at: Optional[datetime]


class AptitudeHistoryResponse(BaseModel):
    """Paginated aptitude history response."""
    items: List[AptitudeHistoryItem]
    total: int
    page: int
    page_size: int


class AptitudeCategoryStats(BaseModel):
    """Statistics for a single category."""
    attempted: int
    correct: int
    accuracy: float


class AptitudeStatsResponse(BaseModel):
    """Complete aptitude statistics."""
    total_attempted: int
    correct: int
    incorrect: int
    accuracy: float
    current_streak: int
    best_streak: int
    by_category: dict[str, AptitudeCategoryStats]


@router.get("/daily-quiz")
async def get_daily_aptitude_quiz(current_user: User = Depends(get_current_user)):
    return aptitude_service.start_session(str(current_user.id))


# ---------------------------------------------------------------------------
# NEW: Save aptitude answer with server-side validation
# ---------------------------------------------------------------------------

@router.post("/answers", response_model=SaveAptitudeAnswerResponse)
async def save_aptitude_answer(
    payload: SaveAptitudeAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Save an answered aptitude question with server-side validation.
    
    The backend MUST validate the answer server-side against the question bank
    and NOT trust is_correct/correct_answer from the frontend.
    
    Uses a unique constraint to prevent duplicate records on double-submit.
    """
    # Load question bank and validate question exists
    question_bank = aptitude_service._load_question_bank()
    question = next(
        (q for q in question_bank if q["id"] == payload.question_id),
        None,
    )
    
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aptitude question not found.",
        )
    
    # Server-side validation: recalculate if answer is correct
    normalized_selected = str(payload.selected_answer).strip().upper()
    actual_correct_answer = str(question.get("correct_answer") or question.get("correct_option") or "").strip()
    
    # Check if selected answer matches in any acceptable format
    valid_options = {"A", "B", "C", "D"}
    is_correct = False
    
    if normalized_selected in valid_options:
        # If selected answer is a letter, compare against correct_option
        is_correct = normalized_selected == question.get("correct_option", "").strip().upper()
    else:
        # Otherwise compare text directly
        is_correct = normalized_selected == actual_correct_answer.upper()
    
    # Create or update attempt (idempotency via unique constraint)
    try:
        attempt = AptitudeAttempt(
            user_id=str(current_user.id),
            session_id=payload.quiz_id,  # Use quiz_id as session_id for consistency
            quiz_id=payload.quiz_id,
            question_id=payload.question_id,
            question=payload.question,
            category=payload.category,
            topic=payload.topic,
            difficulty=payload.difficulty,
            selected_answer=normalized_selected,
            correct_answer=actual_correct_answer,
            is_correct=is_correct,
            score=1 if is_correct else 0,
            time_taken_seconds=payload.time_taken_seconds,
            answered_at=datetime.utcnow(),
        )
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
    except IntegrityError:
        # Unique constraint violation - record already exists for this user+quiz+question
        # Fetch and return existing record (idempotency)
        await db.rollback()
        result = await db.execute(
            select(AptitudeAttempt).where(
                and_(
                    AptitudeAttempt.user_id == str(current_user.id),
                    AptitudeAttempt.quiz_id == payload.quiz_id,
                    AptitudeAttempt.question_id == payload.question_id,
                )
            )
        )
        attempt = result.scalar_one()
    
    return SaveAptitudeAnswerResponse(
        id=attempt.id,
        quiz_id=attempt.quiz_id or attempt.session_id,
        question_id=attempt.question_id,
        is_correct=attempt.is_correct,
        saved=True,
    )


# ---------------------------------------------------------------------------
# NEW: Get user's aptitude history with pagination
# ---------------------------------------------------------------------------

@router.get("/history", response_model=AptitudeHistoryResponse)
async def get_aptitude_history_paginated(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    correct_only: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Get paginated aptitude history for the current user.
    
    Filters:
    - category: Filter by category name
    - correct_only: If True, show only correct answers; if False, show only incorrect
    """
    # Build filter conditions
    conditions = [AptitudeAttempt.user_id == str(current_user.id)]
    
    if category:
        conditions.append(AptitudeAttempt.category == category)
    
    if correct_only is not None:
        conditions.append(AptitudeAttempt.is_correct == correct_only)
    
    # Get total count
    count_result = await db.execute(
        select(func.count(AptitudeAttempt.id)).where(and_(*conditions))
    )
    total = count_result.scalar() or 0
    
    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(
        select(AptitudeAttempt)
        .where(and_(*conditions))
        .order_by(AptitudeAttempt.answered_at.desc(), AptitudeAttempt.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    attempts = result.scalars().all()
    
    items = [
        AptitudeHistoryItem(
            id=attempt.id,
            question_id=attempt.question_id,
            question=attempt.question,
            category=attempt.category,
            topic=attempt.topic,
            difficulty=attempt.difficulty,
            selected_answer=attempt.selected_answer,
            correct_answer=attempt.correct_answer,
            is_correct=attempt.is_correct,
            time_taken_seconds=attempt.time_taken_seconds,
            answered_at=attempt.answered_at,
            created_at=attempt.created_at,
        )
        for attempt in attempts
    ]
    
    return AptitudeHistoryResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


# ---------------------------------------------------------------------------
# NEW: Get aptitude statistics
# ---------------------------------------------------------------------------

@router.get("/stats", response_model=AptitudeStatsResponse)
async def get_aptitude_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Get comprehensive aptitude statistics for the current user.
    
    Includes:
    - Overall accuracy and attempt counts
    - Current and best streaks
    - Performance by category
    """
    # Get all attempts for the user
    result = await db.execute(
        select(AptitudeAttempt)
        .where(AptitudeAttempt.user_id == str(current_user.id))
        .order_by(AptitudeAttempt.answered_at.asc(), AptitudeAttempt.created_at.asc())
    )
    attempts = result.scalars().all()
    
    total_attempted = len(attempts)
    correct = sum(1 for a in attempts if a.is_correct)
    incorrect = total_attempted - correct
    accuracy = round((correct / total_attempted) * 100, 2) if total_attempted > 0 else 0.0
    
    # Calculate current and best streaks
    current_streak = 0
    best_streak = 0
    streak_count = 0
    
    for attempt in attempts:
        if attempt.is_correct:
            streak_count += 1
            current_streak = streak_count
            if streak_count > best_streak:
                best_streak = streak_count
        else:
            streak_count = 0
    
    # Calculate by category
    category_stats: dict[str, dict] = {}
    for attempt in attempts:
        cat = attempt.category or "Unknown"
        if cat not in category_stats:
            category_stats[cat] = {"attempted": 0, "correct": 0}
        category_stats[cat]["attempted"] += 1
        if attempt.is_correct:
            category_stats[cat]["correct"] += 1
    
    by_category = {
        cat: AptitudeCategoryStats(
            attempted=stats["attempted"],
            correct=stats["correct"],
            accuracy=round((stats["correct"] / stats["attempted"]) * 100, 2)
            if stats["attempted"] > 0
            else 0.0,
        )
        for cat, stats in category_stats.items()
    }
    
    return AptitudeStatsResponse(
        total_attempted=total_attempted,
        correct=correct,
        incorrect=incorrect,
        accuracy=accuracy,
        current_streak=current_streak,
        best_streak=best_streak,
        by_category=by_category,
    )


@router.get("/progress")
async def get_aptitude_progress(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    attempts = await db.execute(
        select(AptitudeAttempt).where(AptitudeAttempt.user_id == current_user.id)
    )
    rows = attempts.scalars().all()

    total_questions = len(rows)
    correct_answers = sum(1 for row in rows if row.is_correct)
    incorrect_answers = total_questions - correct_answers
    total_score = sum(int(row.score) for row in rows)
    accuracy = round((correct_answers / total_questions) * 100, 2) if total_questions else 0.0

    return {
        "questions_attempted": total_questions,
        "correct_answers": correct_answers,
        "incorrect_answers": incorrect_answers,
        "accuracy": accuracy,
        "total_score": total_score,
    }


@router.get("/history")
async def get_aptitude_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    result = await db.execute(
        select(AptitudeAttempt)
        .where(AptitudeAttempt.user_id == current_user.id)
        .order_by(AptitudeAttempt.created_at.desc())
    )
    attempts = result.scalars().all()
    return [
        {
            "id": row.id,
            "session_id": row.session_id,
            "question_id": row.question_id,
            "selected_answer": row.selected_answer,
            "correct_answer": row.correct_answer,
            "is_correct": row.is_correct,
            "score": row.score,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in attempts
    ]


@router.post("/answer")
async def submit_aptitude_answer(
    payload: dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    try:
        result = aptitude_service.submit_answer(
            user_id=str(current_user.id),
            quiz_id=payload["quiz_id"],
            question_id=payload["question_id"],
            answer=payload["answer"],
        )
    except (KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="quiz_id, question_id, and answer are required.",
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    question = next(
        (item for item in aptitude_service._load_question_bank() if item["id"] == payload["question_id"]),
        None,
    )
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aptitude question was not found.",
        )

    selected_answer = str(payload["answer"]).strip().upper()
    correct_answer = str(question.get("correct_answer") or question.get("correct_option") or "")
    is_correct = bool(result.get("correct"))
    score = 1 if is_correct else 0

    attempt = AptitudeAttempt(
        user_id=current_user.id,
        session_id=str(payload["quiz_id"]),
        question_id=str(payload["question_id"]),
        selected_answer=selected_answer,
        correct_answer=correct_answer,
        is_correct=is_correct,
        score=score,
    )
    db.add(attempt)
    await db.commit()

    return result


# ---------------------------------------------------------------------------
# AI Hint endpoint
# ---------------------------------------------------------------------------

@router.post("/hint")
async def get_aptitude_hint(
    payload: HintRequest,
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    """Generate a non-revealing AI hint for the given aptitude question.

    Security:
    - Requires a valid JWT (authenticated users only).
    - Score / correct answer is NEVER returned.
    - Gemini API key lives exclusively in the backend environment.
    - Input is length-validated by Pydantic before reaching the service.
    """
    try:
        result = await aptitude_hint_service.generate_hint(
            question=payload.question,
            options=payload.options,
            category=payload.category,
            difficulty=payload.difficulty,
            selected_answer=payload.selected_answer,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI hints are temporarily unavailable. Please try again.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error while generating hint.",
        ) from exc

    return result
