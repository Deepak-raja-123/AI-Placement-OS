from fastapi import APIRouter

from app.api.routes import (
    admin,
    analytics,
    aptitude,
    auth,
    coding,
    communication,
    company,
    community,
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

# Authentication
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])

# User
api_router.include_router(user.router, prefix="/users", tags=["Users"])

# Dashboard
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])

# Roadmap
api_router.include_router(roadmap.router, prefix="/roadmap", tags=["Roadmap"])

# AI Mentor
api_router.include_router(mentor.router, prefix="/mentor", tags=["AI Mentor"])

# Coding
api_router.include_router(coding.router, prefix="/coding", tags=["Coding"])

# Aptitude
api_router.include_router(aptitude.router, prefix="/aptitude", tags=["Aptitude"])

# Communication
api_router.include_router(
    communication.router,
    prefix="/communication",
    tags=["Communication"],
)

# Interview
api_router.include_router(interview.router, prefix="/interview", tags=["Interview"])

# Resume
api_router.include_router(resume.router, prefix="/resume", tags=["Resume"])

# Company
api_router.include_router(company.router, prefix="/company", tags=["Company"])

# Jobs
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])

# Analytics
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])

# Notifications
api_router.include_router(
    notification.router,
    prefix="/notifications",
    tags=["Notifications"],
)

# Community
api_router.include_router(
    community.router,
    prefix="/community",
    tags=["Community"],
)

# Admin
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])