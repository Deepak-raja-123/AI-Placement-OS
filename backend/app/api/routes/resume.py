import os
import shutil
import json

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db

from app.models.user import User
from app.models.resume import ResumeAnalysis

from app.services.resume_service import resume_service


router = APIRouter()


# ============================================================
# Resume Upload Folder
# ============================================================

UPLOAD_FOLDER = "uploads/resumes"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ============================================================
# Production Endpoint
# JWT Protected
# ============================================================

@router.post(
    "/analyze",
    response_model=dict,
)
async def analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Analyze uploaded resume using Gemini AI.

    Requires JWT authentication.

    The analysis result is saved to PostgreSQL.
    """

    # --------------------------------------------------------
    # Validate file
    # --------------------------------------------------------

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file selected.",
        )

    # Only PDF for now
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    # --------------------------------------------------------
    # Create safe filename
    # --------------------------------------------------------

    safe_filename = os.path.basename(file.filename)

    file_path = os.path.join(
        UPLOAD_FOLDER,
        safe_filename,
    )

    # --------------------------------------------------------
    # Save uploaded PDF
    # --------------------------------------------------------

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not save resume: {str(e)}",
        )

    # --------------------------------------------------------
    # Gemini Resume Analysis
    # --------------------------------------------------------

    try:
        result = resume_service.analyze_resume_file(file_path)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume analysis failed: {str(e)}",
        )

    # --------------------------------------------------------
    # Convert Gemini response if necessary
    # --------------------------------------------------------

    if isinstance(result, str):

        try:
            # Remove markdown code fences if Gemini returned them
            cleaned_result = result.strip()

            if cleaned_result.startswith("```json"):
                cleaned_result = cleaned_result[7:]

            if cleaned_result.startswith("```"):
                cleaned_result = cleaned_result[3:]

            if cleaned_result.endswith("```"):
                cleaned_result = cleaned_result[:-3]

            result = json.loads(cleaned_result.strip())

        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500,
                detail="Gemini returned invalid JSON.",
            )

    # --------------------------------------------------------
    # Extract analysis values
    # --------------------------------------------------------

    ats_score = int(
        result.get("ats_score", 0)
    )

    keyword_match_percentage = int(
        result.get("keyword_match_percentage", 0)
    )

    matched_keywords = result.get(
        "matched_keywords",
        [],
    )

    missing_keywords = result.get(
        "missing_keywords",
        [],
    )

    ai_suggestions = result.get(
        "ai_suggestions",
        [],
    )

    # --------------------------------------------------------
    # Save analysis to PostgreSQL
    # --------------------------------------------------------

    analysis = ResumeAnalysis(
        user_id=current_user.id,
        resume_file_url=file_path,
        ats_score=ats_score,
        keyword_match_percentage=keyword_match_percentage,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        ai_suggestions=ai_suggestions,
    )

    try:
        db.add(analysis)

        await db.commit()

        await db.refresh(analysis)

    except Exception as e:

        await db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Could not save resume analysis: {str(e)}",
        )

    # --------------------------------------------------------
    # Return result
    # --------------------------------------------------------

    return {
        "id": analysis.id,
        "resume_file_url": analysis.resume_file_url,
        "ats_score": analysis.ats_score,
        "keyword_match_percentage": (
            analysis.keyword_match_percentage
        ),
        "matched_keywords": analysis.matched_keywords,
        "missing_keywords": analysis.missing_keywords,
        "ai_suggestions": analysis.ai_suggestions,
        "created_at": analysis.created_at,
    }


# ============================================================
# Development Endpoint
# NO JWT
#
# Keep this for local testing.
# ============================================================

@router.post(
    "/analyze-dev",
    response_model=dict,
)
async def analyze_resume_dev(
    file: UploadFile = File(...),
):
    """
    Analyze uploaded resume without authentication.

    Only for local development.

    This endpoint does NOT save the analysis
    to PostgreSQL because there is no logged-in user.
    """

    # --------------------------------------------------------
    # Validate file
    # --------------------------------------------------------

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file selected.",
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    # --------------------------------------------------------
    # Save PDF
    # --------------------------------------------------------

    safe_filename = os.path.basename(file.filename)

    file_path = os.path.join(
        UPLOAD_FOLDER,
        safe_filename,
    )

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not save resume: {str(e)}",
        )

    # --------------------------------------------------------
    # Gemini Analysis
    # --------------------------------------------------------

    try:
        result = resume_service.analyze_resume_file(
            file_path
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume analysis failed: {str(e)}",
        )

    # --------------------------------------------------------
    # Convert JSON string to dictionary
    # --------------------------------------------------------

    if isinstance(result, str):

        try:
            cleaned_result = result.strip()

            if cleaned_result.startswith("```json"):
                cleaned_result = cleaned_result[7:]

            if cleaned_result.startswith("```"):
                cleaned_result = cleaned_result[3:]

            if cleaned_result.endswith("```"):
                cleaned_result = cleaned_result[:-3]

            result = json.loads(
                cleaned_result.strip()
            )

        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500,
                detail="Gemini returned invalid JSON.",
            )

    return result