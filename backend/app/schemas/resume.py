# schemas/resume.py
from pydantic import BaseModel
from typing import List

class ResumeAnalysisResponse(BaseModel):
    ats_score: int
    keyword_match_percentage: int
    matched_keywords: List[str]
    missing_keywords: List[str]
    ai_suggestions: List[str]