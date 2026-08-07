# backend/app/api/routes/__init__.py

from fastapi import APIRouter

from app.api.routes import (
    admin,
    analytics,
    aptitude,
    auth,
    coding,
    communication,
    community,
    company,
    dashboard,
    interview,
    jobs,
    mentor,
    notification,
    resume,
    roadmap,
    user,
)

api_router = APIRouter()

# Registering all route modules with API prefixes and tags
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(user.router, prefix="/user", tags=["User Profile"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(roadmap.router, prefix="/roadmap", tags=["AI Roadmap"])
api_router.include_router(mentor.router, prefix="/mentor", tags=["AI Mentor"])
api_router.include_router(company.router, prefix="/company", tags=["Company Prep"])
api_router.include_router(interview.router, prefix="/interview", tags=["AI Mock Interview"])
api_router.include_router(coding.router, prefix="/coding", tags=["Coding Practice"])
api_router.include_router(resume.router, prefix="/resume", tags=["Resume Intelligence"])
api_router.include_router(aptitude.router, prefix="/aptitude", tags=["Aptitude Module"])
api_router.include_router(communication.router, prefix="/communication", tags=["Communication English"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs Portal"])
api_router.include_router(community.router, prefix="/community", tags=["Community"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(notification.router, prefix="/notification", tags=["Notifications"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin Panel"])