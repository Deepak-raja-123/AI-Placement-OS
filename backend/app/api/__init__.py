from fastapi import APIRouter

# ==========================================
# Authentication
# ==========================================
from app.api.routes.auth import router as auth_router

# ==========================================
# Profile
# ==========================================
from app.api.routes.profile import router as profile_router

# ==========================================
# Dashboard
# ==========================================
from app.api.routes.dashboard import router as dashboard_router

# ==========================================
# Resume
# ==========================================
from app.api.routes.resume import router as resume_router

# ==========================================
# Aptitude
# ==========================================
from app.api.routes.aptitude import router as aptitude_router


# ==========================================
# Main API Router
# ==========================================
api_router = APIRouter(prefix="/api/v1")


# ==========================================
# Authentication
# Final URL:
# /api/v1/auth/*
# ==========================================
api_router.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"],
)


# ==========================================
# Profile
# Final URL:
# /api/v1/profile
# ==========================================
api_router.include_router(
    profile_router,
    tags=["Profile"],
)


# ==========================================
# Dashboard
# Final URL:
# /api/v1/dashboard/*
# ==========================================
api_router.include_router(
    dashboard_router,
    tags=["Dashboard"],
)


# ==========================================
# Resume
# Final URL:
# /api/v1/resume/*
# ==========================================
api_router.include_router(
    resume_router,
    prefix="/resume",
    tags=["Resume"],
)


# ==========================================
# Aptitude
# Final URL:
# /api/v1/aptitude/*
# ==========================================
api_router.include_router(
    aptitude_router,
    prefix="/aptitude",
    tags=["Aptitude"],
)