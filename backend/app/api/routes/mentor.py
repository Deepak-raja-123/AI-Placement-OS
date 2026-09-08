# app/api/routes/mentor.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.user import User
from app.models.profile import StudentProfile
from app.schemas.mentor import ChatRequest
from app.services.mentor_service import mentor_service

router = APIRouter()


@router.post("/chat")
async def chat_with_ai_mentor(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    if not data.message or not data.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty.",
        )

    result = await db.execute(
        select(StudentProfile).where(StudentProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    dream_company = profile.dream_company if profile else None

    profile_payload = {
        "college": profile.college if profile else None,
        "degree": profile.degree if profile else None,
        "department": profile.department if profile else None,
        "current_year": profile.current_year if profile else None,
        "cgpa": profile.cgpa if profile else None,
        "dream_company": dream_company,
        "programming_languages": profile.programming_languages if profile else [],
        "technologies": profile.technologies if profile else [],
        "known_skills": profile.known_skills if profile else [],
        "coding_level": profile.coding_level if profile else None,
        "aptitude_level": profile.aptitude_level if profile else None,
    }

    try:
        return await mentor_service.chat(
            message=data.message,
            conversation_history=data.conversation_history,
            user_name=current_user.full_name,
            dream_company=dream_company,
            profile=profile_payload,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI mentor is temporarily unavailable. Please try again later.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error while generating mentor response.",
        ) from exc
