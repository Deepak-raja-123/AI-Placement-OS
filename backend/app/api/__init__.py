from fastapi import APIRouter

# ==========================================
# All route modules
# ==========================================
from app.api.routes.admin import router as admin_router
from app.api.routes.analytics import router as analytics_router
from app.api.routes.aptitude import router as aptitude_router
from app.api.routes.auth import router as auth_router
from app.api.routes.coding import router as coding_router
from app.api.routes.communication import router as communication_router
from app.api.routes.community import router as community_router
from app.api.routes.company import router as company_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.interview import router as interview_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.mentor import router as mentor_router
from app.api.routes.notification import router as notification_router
from app.api.routes.profile import router as profile_router
from app.api.routes.resume import router as resume_router
from app.api.routes.roadmap import router as roadmap_router
from app.api.routes.user import router as user_router
from app.api.routes.games import router as games_router
from app.api.routes.profile_connections import router as connections_router
from app.api.routes.settings import router as settings_router


# ==========================================
# Main API Router
# ==========================================
api_router = APIRouter()


# ------------------------------------------
# Authentication       /api/v1/auth/*
# ------------------------------------------
api_router.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"],
)

# ------------------------------------------
# User (me + profile upsert) /api/v1/users/*
# ------------------------------------------
api_router.include_router(
    user_router,
    prefix="/users",
    tags=["User"],
)

# ------------------------------------------
# Student Profile      /api/v1/profile/*
# (router already has prefix="/profile" and tags=["Profile"])
# ------------------------------------------
api_router.include_router(
    profile_router,
)

# ------------------------------------------
# Dashboard            /api/v1/dashboard/*
# (router already has prefix="/dashboard" and tags=["Dashboard"])
# ------------------------------------------
api_router.include_router(
    dashboard_router,
)

# ------------------------------------------
# Roadmap              /api/v1/roadmap/*
# ------------------------------------------
api_router.include_router(
    roadmap_router,
    prefix="/roadmap",
    tags=["Roadmap"],
)

# ------------------------------------------
# AI Mentor            /api/v1/mentor/*
# ------------------------------------------
api_router.include_router(
    mentor_router,
    prefix="/mentor",
    tags=["AI Mentor"],
)

# ------------------------------------------
# Coding Practice      /api/v1/coding/*
# ------------------------------------------
api_router.include_router(
    coding_router,
    tags=["Coding"],
)

# ------------------------------------------
# Aptitude             /api/v1/aptitude/*
# ------------------------------------------
api_router.include_router(
    aptitude_router,
    prefix="/aptitude",
    tags=["Aptitude"],
)

# ------------------------------------------
# Communication        /api/v1/communication/*
# ------------------------------------------
api_router.include_router(
    communication_router,
    prefix="/communication",
    tags=["Communication"],
)

# ------------------------------------------
# Mock Interview       /api/v1/interview/*
# ------------------------------------------
api_router.include_router(
    interview_router,
    prefix="/interview",
    tags=["Interview"],
)

# ------------------------------------------
# Resume Intelligence  /api/v1/resume/*
# ------------------------------------------
api_router.include_router(
    resume_router,
    prefix="/resume",
    tags=["Resume"],
)

# ------------------------------------------
# Company Prep         /api/v1/company/*
# ------------------------------------------
api_router.include_router(
    company_router,
    prefix="/company",
    tags=["Company"],
)

# ------------------------------------------
# Jobs Portal          /api/v1/jobs/*
# ------------------------------------------
api_router.include_router(
    jobs_router,
    prefix="/jobs",
    tags=["Jobs"],
)

# ------------------------------------------
# Analytics            /api/v1/analytics/*
# ------------------------------------------
api_router.include_router(
    analytics_router,
    prefix="/analytics",
    tags=["Analytics"],
)

# ------------------------------------------
# Games                /api/v1/games/*
# ------------------------------------------
api_router.include_router(games_router)

# ------------------------------------------
# Connections Game     /api/v1/games/connections/*
# ------------------------------------------
api_router.include_router(
    connections_router,
    prefix="/games",
)

# ------------------------------------------
# Notifications        /api/v1/notifications/*
# ------------------------------------------
api_router.include_router(
    notification_router,
    prefix="/notifications",
    tags=["Notifications"],
)

# ------------------------------------------
# Settings             /api/v1/settings/*
# ------------------------------------------
api_router.include_router(
    settings_router,
    prefix="/settings",
    tags=["Settings"],
)

# ------------------------------------------
# Community            /api/v1/community/*
# ------------------------------------------
api_router.include_router(
    community_router,
    prefix="/community",
    tags=["Community"],
)

# ------------------------------------------
# Admin Panel          /api/v1/admin/*
# ------------------------------------------
api_router.include_router(
    admin_router,
    prefix="/admin",
    tags=["Admin"],
)
