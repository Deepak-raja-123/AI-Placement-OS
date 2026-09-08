# schemas/communication.py
from pydantic import BaseModel
from typing import List

class SpeechAnalysisRequest(BaseModel):
    transcript: str

class SpeechAnalysisResponse(BaseModel):
    words_per_minute: int
    clarity_rating: str
    grammar_score: int
    confidence_score: int
    filler_words_detected: List[str]
    ai_feedback: str