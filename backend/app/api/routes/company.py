# app/api/routes/company.py
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.core.exceptions import NotFoundException
from app.models.user import User
from app.models.profile import StudentProfile

router = APIRouter()

# Static knowledge base — will move to DB in Phase 10
COMPANIES_DB = {
    "zoho": {
        "name": "Zoho",
        "eligibility": "60% or 6.0 CGPA in graduation",
        "rounds": [
            "Aptitude & C Programming",
            "Advanced Programming",
            "Design Round",
            "HR Interview",
        ],
        "coding_pattern": "String Manipulation, Matrix, Recursion, Pointers",
        "important_topics": [
            "C Programming",
            "OOPs Concepts",
            "Data Structures",
            "SQL Querying",
        ],
    },
    "tcs": {
        "name": "TCS (Digital / Prime)",
        "eligibility": "60% throughout 10th, 12th, and Degree",
        "rounds": ["NQT Online Test", "Technical Interview", "HR Round"],
        "coding_pattern": "Arrays, Strings, Maths, Basic Dynamic Programming",
        "important_topics": ["Aptitude", "Java/Python/C++", "DBMS Basics"],
    },
}


@router.get("/{company_slug}")
async def get_company_details(
    company_slug: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    company_data = COMPANIES_DB.get(company_slug.lower())
    if not company_data:
        raise NotFoundException(f"Company '{company_slug}' not found.")

    result = await db.execute(
        select(StudentProfile).where(StudentProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    readiness_breakdown = (
        profile.readiness_breakdown
        if profile and profile.readiness_breakdown
        else {
            "coding": 60,
            "communication": 60,
            "projects": 60,
            "problem_solving": 60,
            "overall": 60,
        }
    )

    return {
        "company": company_data,
        "user_company_readiness": readiness_breakdown,
        "ai_improvement_plan": [
            "Focus 3 days on Advanced Matrix & String problem solving in C/C++.",
            "Complete 2 Voice AI HR Mock Interviews to raise communication score above 75%.",
        ],
    }
