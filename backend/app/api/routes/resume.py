from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db

from app.models.user import User

from app.schemas.resume import ResumeAnalysisResponse
from app.services.resume_service import resume_service

router = APIRouter()


# ==========================================
# Protected Resume Analyzer
# ==========================================

@router.post(
    "/analyze",
    response_model=ResumeAnalysisResponse,
)
async def analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Analyze resume (JWT Protected)
    """

    result = resume_service.analyze_resume_file(
        file.filename
    )

    return result


# ==========================================
# Development Resume Analyzer
# Remove before deployment
# ==========================================

@router.post(
    "/analyze-dev",
    response_model=ResumeAnalysisResponse,
)
async def analyze_resume_dev(
    file: UploadFile = File(...),
):
    """
    Analyze resume without JWT.
    Temporary endpoint for development.
    """

    result = resume_service.analyze_resume_file(
        file.filename
    )

    return result