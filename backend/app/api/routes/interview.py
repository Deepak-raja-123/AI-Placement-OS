# backend/app/api/routes/interview.py

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.api.deps import get_current_user
from app.core.logging import logger
from app.models.user import User
from app.services.interview_service import InterviewService


router = APIRouter()


# ============================================================
# Request Models
# ============================================================

class StartInterviewRequest(BaseModel):
    interview_type: str
    target_company: str


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    user_transcript_or_text: str


# ============================================================
# START INTERVIEW
# POST /api/v1/interview/start
# ============================================================

@router.post("/start")
async def start_interview_session(
    data: StartInterviewRequest,
    current_user: User = Depends(get_current_user),
):
    try:

        result = InterviewService.start_mock_interview(
            interview_type=data.interview_type,
            company=data.target_company,
            user_id=current_user.id,
        )

        return result

    except ValueError as exc:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except RuntimeError as exc:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )

    except Exception as exc:

        logger.error(
            f"Interview start error: user={current_user.id} error={type(exc).__name__}: {exc}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to start interview.",
        )


# ============================================================
# SUBMIT ANSWER
# POST /api/v1/interview/submit-answer
# ============================================================

@router.post("/submit-answer")
async def submit_interview_answer(
    data: SubmitAnswerRequest,
    current_user: User = Depends(get_current_user),
):
    try:

        result = InterviewService.evaluate_answer(
            session_id=data.session_id,
            user_answer=data.user_transcript_or_text,
            user_id=current_user.id,
        )

        evaluation = result.get(
            "evaluation",
            {}
        )

        # ----------------------------------------------------
        # Return format expected by frontend
        # ----------------------------------------------------

        return {
            "session_id": data.session_id,

            "evaluation": {
                "grammar_score": evaluation.get(
                    "grammar_score",
                    0
                ),

                "confidence_score": evaluation.get(
                    "confidence_score",
                    0
                ),

                "technical_accuracy": evaluation.get(
                    "technical_accuracy",
                    0
                ),

                "overall_question_score": evaluation.get(
                    "overall_score",
                    0
                ),

                "ai_feedback": evaluation.get(
                    "ai_feedback",
                    "No feedback available."
                ),

                "strengths": evaluation.get(
                    "strengths",
                    []
                ),

                "weaknesses": evaluation.get(
                    "weaknesses",
                    []
                ),

                "next_question": evaluation.get(
                    "next_question"
                ),
            },
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except RuntimeError as exc:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )

    except Exception as exc:

        logger.error(
            f"Interview evaluation error: user={current_user.id} session={data.session_id} error={type(exc).__name__}: {exc}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to evaluate interview answer.",
        )