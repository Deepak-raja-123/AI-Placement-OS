# schemas/profile.py
from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional, Dict, Any

class ProfileCreateOrUpdate(BaseModel):
    college: str
    degree: str
    department: str
    current_year: str # 'First Year', 'Second Year', etc.
    cgpa: float = Field(..., ge=0.0, le=10.0)
    backlogs: int = Field(default=0, ge=0)
    programming_languages: List[str] = []
    technologies: List[str] = []
    known_skills: List[str] = []
    dream_company: str
    dream_package: str
    available_daily_hours: int = Field(default=4, ge=1, le=16)
    coding_level: str = "Intermediate"
    english_level: str = "Intermediate"
    aptitude_level: str = "Intermediate"
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None

class ProfileResponse(ProfileCreateOrUpdate):
    id: str
    user_id: str
    overall_readiness_score: int
    readiness_breakdown: Dict[str, int]

    class Config:
        from_attributes = True