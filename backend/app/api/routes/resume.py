# app/api/routes/resume.py
from fastapi import APIRouter, Depends, UploadFile, File
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/analyze")
async def analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    return {
        "file_name": file.filename,
        "ats_score": 92,
        "keyword_match_percentage": 88,
        "matched_keywords": ["React", "FastAPI", "PostgreSQL", "Docker", "Git"],
        "missing_keywords": ["Kubernetes", "Redis", "System Design"],
        "ai_recommendations": [
            "Quantify achievements in project bullet points (e.g., 'Improved API latency by 40%').",
            "Add link to hosted live projects alongside GitHub repository links.",
        ],
    }
