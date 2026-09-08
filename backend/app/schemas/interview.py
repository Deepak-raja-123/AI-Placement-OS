# schemas/interview.py
from pydantic import BaseModel
from typing import List, Optional

class StartInterviewRequest(BaseModel):
    interview_type: str # 'HR', 'Technical', 'Behavioral'
    target_company: str

class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    user_answer: str

class EvaluationResult(BaseModel):
    grammar_score: int
    confidence_score: int
    technical_accuracy: int
    overall_score: int
    ai_feedback: str
    strengths: List[str] = []
    weaknesses: List[str] = []
    next_question: Optional[dict] = None