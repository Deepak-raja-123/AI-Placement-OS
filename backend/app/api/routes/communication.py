# app/api/routes/communication.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


class SpeechAnalysisRequest(BaseModel):
    audio_transcript: str


@router.post("/analyze-speech")
async def analyze_speech_quality(
    data: SpeechAnalysisRequest, current_user: User = Depends(get_current_user)
):
    return {
        "words_per_minute": 135,
        "clarity_rating": "Excellent",
        "grammar_errors": 1,
        "filler_words_detected": ["um", "like"],
        "confidence_index": 82,
        "ai_feedback": (
            "Your pace is comfortable. "
            "Try reducing filler words like 'um' during sentence transitions."
        ),
    }
