# app/api/routes/coding.py

import datetime
import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.core.logging import logger

from app.models.user import User
from app.models.coding import CodingQuestion, UserSubmission, CodingSubmission, UserCodingProgress, CodingDraft

from app.services.coding_service import coding_service
from app.services.structured_coding_service import structured_coding_service

from app.services.code_runner import (
    MAX_CODE_LENGTH,
    SUPPORTED_LANGUAGES,
    normalize_language,
)


router = APIRouter(
    prefix="/coding",
    tags=["Coding"],
)


def load_hidden_coding_question_ids() -> set[str]:
    """Safely load hidden IDs from the JSON report; invalid or missing data is ignored."""
    json_path = Path(__file__).resolve().parents[3] / "data" / "hidden_coding_question_ids.json"

    try:
        payload = json.loads(json_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return set()

    hidden_ids: set[str] = set()

    questions = payload.get("questions", []) if isinstance(payload, dict) else []
    for item in questions:
        if not isinstance(item, dict):
            continue
        question_id = item.get("question_id")
        if isinstance(question_id, str) and question_id.strip():
            hidden_ids.add(question_id.strip())

    return hidden_ids


# ============================================================
# Pydantic Schemas — Problem Browsing (no hidden test cases)
# ============================================================


class CodingProblemListItem(BaseModel):
    id: str
    title: str
    description: str
    difficulty: str
    topic: str
    company_tags: list[str]


class SampleTestCase(BaseModel):
    input: str
    expected_output: str


class CodingProblemDetail(BaseModel):
    id: str
    title: str
    description: str
    difficulty: str
    topic: str
    company_tags: list[str]
    sample_test_cases: list[SampleTestCase]
    hints: list[str] = []
    starter_code: dict[str, str] = {}
    xp_reward: int = 10
    estimated_minutes: int = 20


class CodingProgressItem(BaseModel):
    problem_id: str
    status: str
    attempts: int
    hints_used: int
    xp_earned: int
    last_language: str
    solved_at: Optional[str] = None
    last_submission_at: Optional[str] = None


class CodingProgressSummary(BaseModel):
    total_problems: int
    solved_problems: int
    progress: list[CodingProgressItem]


# ============================================================
# List all coding problems (no hidden test cases)
#
# GET /api/v1/coding/problems
# ============================================================


@router.get(
    "/problems",
    response_model=list[CodingProblemListItem],
    summary="List all available coding problems",
)
async def list_problems(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Returns available coding questions from PostgreSQL while excluding hidden IDs
    from the JSON report. Hidden test cases are never returned.
    """
    hidden_ids = load_hidden_coding_question_ids()
    result = await db.execute(select(CodingQuestion))
    questions = result.scalars().all()

    filtered_questions = [q for q in questions if q.id not in hidden_ids]
    return [
        CodingProblemListItem(
            id=q.id,
            title=q.title,
            description=q.description,
            difficulty=q.difficulty,
            topic=q.topic,
            company_tags=q.company_tags or [],
        )
        for q in filtered_questions
    ]


# ============================================================
# Get single coding problem (with sample test cases, no hidden)
#
# GET /api/v1/coding/problems/{problem_id}
# ============================================================


@router.get(
    "/problems/{problem_id}",
    response_model=CodingProblemDetail,
    summary="Get a single coding problem by ID",
)
async def get_problem(
    problem_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Returns one coding question including sample_test_cases.
    hidden_test_cases are NEVER returned.
    Returns 404 if the problem does not exist.
    """
    result = await db.execute(
        select(CodingQuestion).where(CodingQuestion.id == problem_id)
    )
    question = result.scalar_one_or_none()

    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Coding problem '{problem_id}' not found.",
        )

    # Build sample test cases — safe to return
    sample_cases = [
        SampleTestCase(
            input=str(tc.get("input", "")),
            expected_output=str(tc.get("expected_output", "")),
        )
        for tc in (question.sample_test_cases or [])
    ]

    return CodingProblemDetail(
        id=question.id,
        title=question.title,
        description=question.description,
        difficulty=question.difficulty,
        topic=question.topic,
        company_tags=question.company_tags or [],
        sample_test_cases=sample_cases,
        hints=question.hints or [],
        starter_code=question.starter_code or {},
        xp_reward=question.xp_reward or 10,
        estimated_minutes=question.estimated_minutes or 20,
    )


@router.get("/progress")
async def get_user_coding_progress(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    total_problems = await db.scalar(select(func.count()).select_from(CodingQuestion)) or 0

    result = await db.execute(
        select(UserCodingProgress).where(UserCodingProgress.user_id == current_user.id)
    )
    progress_rows = result.scalars().all()
    progress = [
        {
            "problem_id": row.question_id,
            "status": row.status,
            "attempts": row.attempts,
            "hints_used": row.hints_used,
            "xp_earned": row.xp_earned,
            "last_language": row.last_language,
            "solved_at": row.solved_at.isoformat() if row.solved_at else None,
            "last_submission_at": row.last_submission_at.isoformat() if row.last_submission_at else None,
        }
        for row in progress_rows
    ]

    submission_rows = (await db.execute(
        select(CodingSubmission).where(CodingSubmission.user_id == current_user.id)
    )).scalars().all()

    problems_attempted = len(submission_rows)
    problems_completed = sum(1 for row in submission_rows if row.completed)
    successful_submissions = sum(1 for row in submission_rows if row.completed and row.status == "Accepted")
    failed_submissions = sum(1 for row in submission_rows if row.status != "Accepted")
    completion_percentage = round((problems_completed / total_problems) * 100, 2) if total_problems else 0.0
    solved_problems = sum(1 for row in progress_rows if row.status == "solved")

    return {
        "total_problems": int(total_problems),
        "solved_problems": solved_problems,
        "completed_problems": problems_completed,
        "problems_attempted": problems_attempted,
        "problems_completed": problems_completed,
        "successful_submissions": successful_submissions,
        "failed_submissions": failed_submissions,
        "completion_percentage": completion_percentage,
        "progress": progress,
    }


# ============================================================
# Request / Response Models
# ============================================================


class CodeExecuteRequest(BaseModel):
    language: str = Field(
        ...,
        description="Programming language. Currently only Python is supported.",
    )

    code: str = Field(
        ...,
        description="Source code to execute.",
    )

    problem_id: str = Field(
        default="",
        description="Coding problem identifier.",
    )


class CodeExecuteResponse(BaseModel):
    status: str

    stdout: Optional[str] = None

    stderr: Optional[str] = None

    runtime_ms: float

    memory_mb: float = 0.0

    test_cases_passed: int = 0

    total_test_cases: int = 0


class CodeReviewRequest(BaseModel):
    language: str

    code: str


class SaveCodeDraftRequest(BaseModel):
    problem_id: str = Field(..., description="Coding problem identifier.")
    language: str = Field(..., description="Programming language used for the draft.")
    code: str = Field(..., description="Current source code to save.")


class SaveCodeDraftResponse(BaseModel):
    saved: bool
    problem_id: str
    language: str
    updated_at: datetime.datetime


class SavedCodeDraft(BaseModel):
    problem_id: str
    language: str
    code: str
    updated_at: datetime.datetime


class GetCodeDraftResponse(BaseModel):
    success: bool
    draft: Optional[SavedCodeDraft] = None


# ============================================================
# Save Code Draft
#
# POST /api/v1/coding/save
# ============================================================


@router.post(
    "/save",
    response_model=SaveCodeDraftResponse,
    summary="Save the current coding draft for the authenticated user",
)
async def save_code_draft_endpoint(
    data: SaveCodeDraftRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    problem_id = data.problem_id.strip()
    if not problem_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="problem_id is required.",
        )

    result = await db.execute(
        select(CodingQuestion).where(CodingQuestion.id == problem_id)
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Coding problem '{problem_id}' not found.",
        )

    language = data.language.strip().lower()
    if not language:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="language is required.",
        )

    existing_draft = await db.execute(
        select(CodingDraft).where(
            CodingDraft.user_id == current_user.id,
            CodingDraft.problem_id == problem_id,
            CodingDraft.language == language,
        )
    )
    draft = existing_draft.scalar_one_or_none()

    now = datetime.datetime.utcnow()
    if draft is None:
        draft = CodingDraft(
            user_id=current_user.id,
            problem_id=problem_id,
            language=language,
            code=data.code,
            created_at=now,
            updated_at=now,
        )
        db.add(draft)
    else:
        draft.code = data.code
        draft.updated_at = now

    try:
        await db.commit()
        await db.refresh(draft)
    except Exception as exc:
        await db.rollback()
        logger.error(
            "Failed to save coding draft: "
            f"user={current_user.id} problem={problem_id} language={language} error={type(exc).__name__}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save draft.",
        )

    logger.info(
        "Coding draft saved: "
        f"user={current_user.id} problem={problem_id} language={language}"
    )

    return SaveCodeDraftResponse(
        saved=True,
        problem_id=draft.problem_id,
        language=draft.language,
        updated_at=draft.updated_at,
    )


# ============================================================
# Get Saved Code Draft
#
# GET /api/v1/coding/draft
# ============================================================


@router.get(
    "/draft",
    response_model=GetCodeDraftResponse,
    summary="Get the authenticated user's saved coding draft",
)
async def get_code_draft_endpoint(
    problem_id: str = Query(..., description="Coding problem identifier."),
    language: str = Query(..., description="Programming language used for the draft."),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    normalized_problem_id = problem_id.strip()
    normalized_language = language.strip().lower()

    if not normalized_problem_id or not normalized_language:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="problem_id and language are required.",
        )

    result = await db.execute(
        select(CodingDraft).where(
            CodingDraft.user_id == current_user.id,
            CodingDraft.problem_id == normalized_problem_id,
            CodingDraft.language == normalized_language,
        )
    )
    draft = result.scalar_one_or_none()

    return GetCodeDraftResponse(
        success=True,
        draft=(
            SavedCodeDraft(
                problem_id=draft.problem_id,
                language=draft.language,
                code=draft.code,
                updated_at=draft.updated_at,
            )
            if draft
            else None
        ),
    )


# ============================================================
# Execute Coding Problem
#
# POST /api/v1/coding/execute
# ============================================================


@router.post(
    "/execute",
    response_model=CodeExecuteResponse,
    summary="Execute code against coding problem test cases",
)
async def execute_code_endpoint(
    data: CodeExecuteRequest,

    current_user: User = Depends(
        get_current_user
    ),

    db: AsyncSession = Depends(
        get_async_db
    ),
):
    """
    Execute user-submitted code against the selected
    coding problem's sample and hidden test cases.

    Flow:

        User
          ↓
        JWT authentication
          ↓
        CodingQuestion from PostgreSQL
          ↓
        CodingService
          ↓
        Docker sandbox
          ↓
        Test case comparison
          ↓
        UserSubmission saved
          ↓
        Result returned
    """

    # ========================================================
    # Validation
    # ========================================================

    lang = normalize_language(data.language)

    # --------------------------------------------------------
    # Language
    # --------------------------------------------------------

    if lang not in SUPPORTED_LANGUAGES:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Language '{data.language}' is not supported. "
                f"Supported languages: "
                f"{sorted(SUPPORTED_LANGUAGES)}"
            ),
        )

    # --------------------------------------------------------
    # Empty code
    # --------------------------------------------------------

    if not data.code or not data.code.strip():

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Code cannot be empty.",
        )

    # --------------------------------------------------------
    # Code length
    # --------------------------------------------------------

    if len(data.code) > MAX_CODE_LENGTH:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Code exceeds maximum allowed length "
                f"of {MAX_CODE_LENGTH} characters."
            ),
        )

    # --------------------------------------------------------
    # Problem ID
    # --------------------------------------------------------

    problem_id = data.problem_id.strip()

    if not problem_id:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="problem_id is required.",
        )

    # ========================================================
    # Find Coding Question
    # ========================================================

    result = await db.execute(
        select(CodingQuestion).where(
            CodingQuestion.id == problem_id
        )
    )

    question = result.scalar_one_or_none()

    if question is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Coding problem '{problem_id}' not found.",
        )

    # ========================================================
    # Execute test cases
    # ========================================================

    try:

        if question.execution_mode == "structured":
            execution_result = await structured_coding_service.run_code_async(
                language=lang,
                code=data.code,
                test_cases=(question.sample_test_cases or []) + (question.hidden_test_cases or []),
            )
        else:
            execution_result = await coding_service.run_code_async(
                language=lang,
                code=data.code,
                sample_test_cases=question.sample_test_cases or [],
                hidden_test_cases=question.hidden_test_cases or [],
            )

    except Exception as exc:

        logger.error(
            "Coding execution failed: "
            f"user={current_user.id} "
            f"problem={problem_id} "
            f"error={type(exc).__name__}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "Code execution failed due to an "
                "internal server error."
            ),
        )

    # ========================================================
    # Save User Submission
    # ========================================================

    submission = UserSubmission(
        user_id=current_user.id,
        question_id=question.id,
        language=lang,
        code=data.code,
        status=execution_result["status"],
        runtime_ms=execution_result["runtime_ms"],
        memory_mb=execution_result.get(
            "memory_mb",
            0.0,
        ),
    )
    db.add(submission)

    user_submission = CodingSubmission(
        user_id=current_user.id,
        problem_id=question.id,
        language=lang,
        code=data.code,
        status=execution_result["status"],
        score=1 if execution_result["status"] == "Accepted" else 0,
        completed=execution_result["status"] == "Accepted",
    )
    db.add(user_submission)

    progress_record = await db.execute(
        select(UserCodingProgress).where(
            UserCodingProgress.user_id == current_user.id,
            UserCodingProgress.question_id == question.id,
        )
    )
    progress = progress_record.scalar_one_or_none()

    now = datetime.datetime.utcnow()
    if progress is None:
        progress = UserCodingProgress(
            user_id=current_user.id,
            question_id=question.id,
            status="in_progress",
            attempts=0,
            hints_used=0,
            xp_earned=0,
            last_language=lang,
            last_submission_at=now,
        )
        db.add(progress)

    progress.attempts += 1
    progress.last_language = lang
    progress.last_submission_at = now

    if execution_result["status"] == "Accepted":
        progress.status = "solved"
        progress.solved_at = now
        earned = int(question.xp_reward or 10)
        progress.xp_earned = earned
        current_user.xp += earned
    elif progress.status == "not_started":
        progress.status = "in_progress"

    try:

        await db.commit()

    except Exception as exc:

        await db.rollback()

        logger.error(
            "Failed to save coding submission: "
            f"user={current_user.id} "
            f"problem={problem_id} "
            f"error={type(exc).__name__}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save submission.",
        )

    # ========================================================
    # Logging
    # ========================================================

    logger.info(
        "Code submission: "
        f"user={current_user.id} "
        f"problem={problem_id} "
        f"language={lang} "
        f"status={execution_result['status']} "
        f"passed={execution_result['test_cases_passed']}/"
        f"{execution_result['total_test_cases']} "
        f"runtime={execution_result['runtime_ms']}ms"
    )

    # ========================================================
    # Return response
    # ========================================================

    return CodeExecuteResponse(
        status=execution_result["status"],

        stdout=(
            execution_result.get("stdout")
            or None
        ),

        stderr=(
            execution_result.get("stderr")
            or None
        ),

        runtime_ms=execution_result["runtime_ms"],

        memory_mb=execution_result.get(
            "memory_mb",
            0.0,
        ),

        test_cases_passed=execution_result[
            "test_cases_passed"
        ],

        total_test_cases=execution_result[
            "total_test_cases"
        ],
    )


# ============================================================
# AI Review
#
# POST /api/v1/coding/ai-review
# ============================================================


@router.post(
    "/ai-review"
)
async def review_code_with_ai(
    data: CodeReviewRequest,

    current_user: User = Depends(
        get_current_user
    ),
):
    """
    AI-powered code review.

    Currently returns static analysis.
    Gemini integration can be connected later.
    """

    return {
        "time_complexity": "O(N)",

        "space_complexity": "O(N)",

        "code_quality_score": 88,

        "ai_suggestions": [
            (
                "Use two-pointer technique to "
                "reduce space complexity to O(1)."
            ),
            (
                "Add edge cases check for "
                "empty list input."
            ),
        ],
    }