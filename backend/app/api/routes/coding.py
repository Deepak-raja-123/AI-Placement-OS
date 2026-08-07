# app/api/routes/coding.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


class CodeExecuteRequest(BaseModel):
    language: str  # 'python', 'java', 'cpp', 'javascript'
    code: str
    problem_id: str


class CodeReviewRequest(BaseModel):
    language: str
    code: str


@router.post("/execute")
async def execute_code(
    data: CodeExecuteRequest, current_user: User = Depends(get_current_user)
):
    return {
        "status": "Accepted",
        "runtime_ms": 42,
        "memory_mb": 14.2,
        "test_cases_passed": 12,
        "total_test_cases": 12,
        "stdout": "Output: [0, 1]",
    }


@router.post("/ai-review")
async def review_code_with_ai(
    data: CodeReviewRequest, current_user: User = Depends(get_current_user)
):
    return {
        "time_complexity": "O(N)",
        "space_complexity": "O(N)",
        "code_quality_score": 88,
        "ai_suggestions": [
            "Use two-pointer technique to reduce space complexity to O(1).",
            "Add edge cases check for empty list input.",
        ],
    }
