from typing import Any, Optional
from pydantic import BaseModel, Field
from app.schemas.job import JobListing


class JobCollectionRequest(BaseModel):
    jobs: list[JobListing] = Field(default_factory=list, max_length=100)
    limit: int = Field(default=10, ge=1, le=50)


class JobMatchFactors(BaseModel):
    skills: int = Field(ge=0, le=100)
    role: int = Field(ge=0, le=100)
    experience: Optional[int] = Field(default=None, ge=0, le=100)
    location: int = Field(ge=0, le=100)
    education: int = Field(ge=0, le=100)


class JobMatchResult(BaseModel):
    job_id: str
    match_score: int = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    recommendation: str
    why_matches: list[str] = Field(default_factory=list)
    match_factors: JobMatchFactors


class JobMarketAnalytics(BaseModel):
    total_jobs: int = Field(ge=0)
    jobs_by_city: list[dict[str, Any]]
    jobs_by_state: list[dict[str, Any]]
    jobs_by_role: list[dict[str, Any]]
    jobs_by_skill: list[dict[str, Any]]
    jobs_by_experience: list[dict[str, Any]]
    jobs_by_employment_type: list[dict[str, Any]]
    remote_jobs: int = Field(ge=0)
    onsite_or_unspecified_jobs: int = Field(ge=0)
    remote_available: bool
    salary: dict[str, Any]


class JobMatchRequest(BaseModel):
    job: JobListing


class SkillGapResponse(BaseModel):
    job_id: str
    user_skills: list[str]
    required_skills: list[str]
    missing_skills: list[str]
    learning_areas: list[str]
