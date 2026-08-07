# app/api/routes/interview.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


class StartInterviewRequest(BaseModel):
    interview_type: str  # 'HR', 'Technical', 'Behavioral', 'Managerial'
    target_company: str


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    user_transcript_or_text: str


@router.post("/start")
async def start_interview_session(
    data: StartInterviewRequest, current_user: User = Depends(get_current_user)
):
    return {
        "session_id": "int_sess_9921",
        "interview_type": data.interview_type,
        "target_company": data.target_company,
        "first_question": {
            "id": "q1",
            "question": (
                f"Tell me about a challenging technical project you built "
                f"and how it prepares you for {data.target_company}."
            ),
        },
    }


@router.post("/submit-answer")
async def submit_interview_answer(
    data: SubmitAnswerRequest, current_user: User = Depends(get_current_user)
):
    return {
        "session_id": data.session_id,
        "evaluation": {
            "grammar_score": 85,
            "confidence_score": 78,
            "technical_accuracy": 90,
            "overall_question_score": 84,
            "ai_feedback": (
                "Great structural answer using STAR method. "
                "Try to speak slightly slower for clarity."
            ),
            "next_question": {
                "id": "q2",
                "question": "How do you handle conflict in a software engineering team?",
            },
        },
    }
