# schemas/company.py
from pydantic import BaseModel
from typing import List, Dict

class CompanyPrepResponse(BaseModel):
    company_name: str
    eligibility_criteria: str
    selection_process: List[str]
    coding_pattern: str
    important_topics: List[str]
    readiness_score: int
    readiness_breakdown: Dict[str, int]
    ai_improvement_plan: List[str]