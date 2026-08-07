# schemas/coding.py
from pydantic import BaseModel
from typing import List, Optional

class CodeExecuteRequest(BaseModel):
    language: str
    code: str
    problem_id: str

class CodeExecuteResponse(BaseModel):
    status: str # 'Accepted', 'Wrong Answer', 'Error'
    runtime_ms: float
    memory_mb: float
    test_cases_passed: int
    total_test_cases: int
    stdout: Optional[str] = None

class CodeReviewResponse(BaseModel):
    score: int
    time_complexity: str
    space_complexity: str
    suggestions: List[str]
    refactored_code: Optional[str] = None