# schemas/job.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class JobSearchRequest(BaseModel):
    """
    Job search request parameters.

    Used for validating and parsing job search queries from the frontend.
    """
    keyword: Optional[str] = Field(
        None,
        description="Search keyword (job title, skills, etc.)",
        max_length=100,
    )
    location: Optional[str] = Field(
        None,
        description="Search location",
        max_length=100,
    )
    page: int = Field(
        1,
        ge=1,
        description="Page number (1-indexed)",
    )
    results_per_page: int = Field(
        10,
        ge=1,
        le=50,
        description="Number of results per page",
    )
    category: Optional[str] = Field(
        None,
        description="Job category filter",
        max_length=50,
    )
    full_time: Optional[bool] = Field(
        None,
        description="Filter for full-time jobs",
    )
    permanent: Optional[bool] = Field(
        None,
        description="Filter for permanent positions",
    )
    salary_min: Optional[int] = Field(
        None,
        ge=0,
        description="Minimum salary filter",
    )
    sort_by: Optional[str] = Field(
        None,
        description="Sort order (date, salary, relevance)",
        max_length=20,
    )

    class Config:
        json_schema_extra = {
            "example": {
                "keyword": "Python Developer",
                "location": "London",
                "page": 1,
                "results_per_page": 10,
                "full_time": True,
                "permanent": True,
                "salary_min": 30000,
            }
        }


class JobListing(BaseModel):
    """
    Normalized job listing from Adzuna API.

    Represents a single job posting with essential information.
    """
    id: str = Field(..., description="Unique job ID from Adzuna")
    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location")
    description: Optional[str] = Field(
        None,
        description="Job description (truncated)",
    )
    salary_min: Optional[int] = Field(
        None,
        description="Minimum salary in the normalized currency",
    )
    salary_max: Optional[int] = Field(
        None,
        description="Maximum salary in the normalized currency",
    )
    currency: Optional[str] = Field(
        None,
        description="ISO 4217 currency code for salary values",
    )
    match_score: Optional[int] = Field(None, ge=0, le=100)
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    recommendation: Optional[str] = None
    why_matches: List[str] = Field(default_factory=list)
    match_factors: dict = Field(default_factory=dict)
    contract_type: Optional[str] = Field(
        None,
        description="Contract type (Permanent, Temporary, etc.)",
    )
    contract_time: Optional[str] = Field(
        None,
        description="Contract time (Full-time, Part-time, etc.)",
    )
    category: Optional[str] = Field(
        None,
        description="Job category",
    )
    created: Optional[str] = Field(
        None,
        description="Date posted (ISO format)",
    )
    redirect_url: Optional[str] = Field(
        None,
        description="URL to apply for the job",
    )


class JobSearchResponse(BaseModel):
    """
    Paginated job search response.

    Contains a list of job listings and pagination metadata.
    """
    jobs: List[JobListing] = Field(..., description="List of job listings")
    total: int = Field(..., ge=0, description="Total number of matching jobs")
    page: int = Field(..., ge=1, description="Current page number")
    pages: int = Field(..., ge=1, description="Total number of pages")
    results_per_page: int = Field(
        ...,
        ge=1,
        le=50,
        description="Number of results per page",
    )


class SavedJobRequest(BaseModel):
    job: JobListing


class JobMatchResponse(BaseModel):
    job_id: str
    match_score: int = Field(..., ge=0, le=100)
    matched_skills: List[str]
    missing_skills: List[str]
    recommendation: str
    why_matches: List[str] = Field(default_factory=list)
    match_factors: dict = Field(default_factory=dict)


class JobResponse(BaseModel):
    """Legacy job response (deprecated, kept for backward compatibility)."""
    id: str
    title: str
    company_name: str
    job_type: str
    location: str
    package_offered: str
    match_percentage: int
    apply_link: str
    deadline: Optional[datetime] = None
