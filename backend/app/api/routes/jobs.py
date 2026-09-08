# app/api/routes/jobs.py
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_async_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.job import JobListing, JobMatchResponse, JobSearchRequest, JobSearchResponse, SavedJobRequest
from app.schemas.job_market import JobCollectionRequest, JobMarketAnalytics, JobMatchRequest, JobMatchResult, SkillGapResponse
from app.services.adzuna_service import adzuna_service
from app.services.job_match_service import calculate_match, SKILL_PATTERNS
from app.services.job_market_service import analyze_jobs, rank_jobs
from app.models.job import SavedJob
from app.models.profile import StudentProfile
from app.models.resume import ResumeAnalysis
from typing import Optional

router = APIRouter()


async def _user_context(db: AsyncSession, user_id: str):
    profile = await db.scalar(select(StudentProfile).where(StudentProfile.user_id == user_id))
    resume = await db.scalar(
        select(ResumeAnalysis).where(ResumeAnalysis.user_id == user_id).order_by(ResumeAnalysis.created_at.desc())
    )
    return profile, resume


@router.get("/")
async def get_job_listings(current_user: User = Depends(get_current_user)):
    """Legacy endpoint: Returns mock job listings."""
    return {
        "jobs": [
            {
                "id": "job_1",
                "title": "Software Development Engineer Intern",
                "company": "Zoho",
                "location": "Chennai / Remote",
                "stipend": "₹35,000 / month",
                "match_percentage": 91,
            },
            {
                "id": "job_2",
                "title": "Graduate Trainee Engineer",
                "company": "TCS Digital",
                "location": "Pan India",
                "package": "₹7.0 LPA",
                "match_percentage": 85,
            },
        ]
    }


@router.get("/search", response_model=JobSearchResponse)
async def search_jobs(
    keyword: Optional[str] = Query(None, description="Job search keyword"),
    location: Optional[str] = Query(None, description="Job search location"),
    page: int = Query(1, ge=1, description="Page number"),
    results_per_page: int = Query(10, ge=1, le=50, description="Results per page"),
    category: Optional[str] = Query(None, description="Job category"),
    full_time: Optional[bool] = Query(None, description="Filter for full-time jobs"),
    permanent: Optional[bool] = Query(None, description="Filter for permanent jobs"),
    salary_min: Optional[int] = Query(None, ge=0, description="Minimum salary"),
    sort_by: Optional[str] = Query(None, description="Sort order"),
    country_code: str = Query("in", description="Country code (India by default)"),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
) -> JobSearchResponse:
    """
    Search for jobs using Adzuna API.

    Supports filtering by keyword, location, contract type, salary, and country.

    Query Parameters:
    - keyword: Job search term
    - location: Job location
    - page: Page number (1-indexed)
    - results_per_page: Number of results per page (1-50)
    - category: Job category filter
    - full_time: Filter for full-time positions
    - permanent: Filter for permanent positions
    - salary_min: Minimum salary filter
    - sort_by: Sort order (date, salary, relevance)
    - country_code: Country code for job search (default: 'in')

    Returns:
        JobSearchResponse with normalized job listings and pagination info
    """
    result = adzuna_service.search_jobs(
        keyword=keyword,
        location=location,
        page=page,
        results_per_page=results_per_page,
        category=category,
        full_time=full_time,
        permanent=permanent,
        salary_min=salary_min,
        sort_by=sort_by,
        country_code=country_code,
    )

    profile = None
    resume = None
    if hasattr(db, "scalar"):
        profile = await db.scalar(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
        resume = await db.scalar(
            select(ResumeAnalysis)
            .where(ResumeAnalysis.user_id == current_user.id)
            .order_by(ResumeAnalysis.created_at.desc())
        )
    for job in result["jobs"]:
        job.update(calculate_match(profile, resume, job))

    return JobSearchResponse(**result)


@router.get("/analytics", response_model=JobMarketAnalytics)
async def get_job_market_analytics(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    rows = await db.scalars(select(SavedJob).where(SavedJob.user_id == current_user.id))
    return analyze_jobs([row.job_data for row in rows])


@router.post("/recommendations", response_model=list[JobListing])
async def get_job_recommendations(
    payload: JobCollectionRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    profile, resume = await _user_context(db, current_user.id)
    ranked = rank_jobs(profile, resume, [job.model_dump() for job in payload.jobs], payload.limit)
    return ranked


@router.post("/match", response_model=JobMatchResult)
async def match_job_request(
    payload: JobMatchRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    profile, resume = await _user_context(db, current_user.id)
    result = calculate_match(profile, resume, payload.job.model_dump())
    return {"job_id": payload.job.id, **result}


@router.post("/skill-gap", response_model=SkillGapResponse)
async def get_skill_gap(
    payload: JobMatchRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    profile, resume = await _user_context(db, current_user.id)
    user_skills = sorted({str(skill).title() for source in (profile.programming_languages, profile.technologies, profile.known_skills) for skill in (source or [])} if profile else set())
    if resume:
        user_skills = sorted(set(user_skills) | {str(skill).title() for skill in (resume.matched_keywords or [])})
    text = " ".join(str(payload.job.model_dump().get(key) or "") for key in ("title", "description", "category")).lower()
    required = [skill.title() for skill in SKILL_PATTERNS if skill in text]
    missing = [skill for skill in required if skill not in user_skills]
    return {"job_id": payload.job.id, "user_skills": user_skills, "required_skills": required, "missing_skills": missing, "learning_areas": missing}


@router.get("/saved", response_model=list[JobListing])
async def list_saved_jobs(
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    rows = await db.scalars(
        select(SavedJob).where(SavedJob.user_id == current_user.id).order_by(SavedJob.created_at.desc())
    )
    return [row.job_data for row in rows]


@router.post("/saved", response_model=JobListing, status_code=status.HTTP_201_CREATED)
async def save_job(
    payload: SavedJobRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    job = payload.job
    saved = SavedJob(
        user_id=current_user.id,
        external_job_id=job.id,
        title=job.title,
        company=job.company,
        location=job.location,
        job_url=job.redirect_url or "",
        job_data=job.model_dump(),
    )
    db.add(saved)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Job is already saved")
    return job


@router.delete("/saved/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unsave_job(
    job_id: str,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    saved = await db.scalar(
        select(SavedJob).where(SavedJob.user_id == current_user.id, SavedJob.external_job_id == job_id)
    )
    if saved is None:
        raise HTTPException(status_code=404, detail="Saved job not found")
    await db.delete(saved)
    await db.commit()


@router.get("/saved/{job_id}", response_model=JobListing)
async def get_saved_job(
    job_id: str,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    saved = await db.scalar(
        select(SavedJob).where(SavedJob.user_id == current_user.id, SavedJob.external_job_id == job_id)
    )
    if saved is None:
        raise HTTPException(status_code=404, detail="Job details are no longer available")
    return saved.job_data


@router.post("/{job_id}/match", response_model=JobMatchResponse)
async def match_job(
    job_id: str,
    job: JobListing,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    profile = await db.scalar(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
    resume = await db.scalar(
        select(ResumeAnalysis)
        .where(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
    )
    result = calculate_match(profile, resume, job.model_dump())
    return {"job_id": job_id, **result}

