# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.core.exceptions import register_exception_handlers

# Import all models so SQLAlchemy registers them
import app.models

# IMPORTANT:
# Your project registers API routers through app.api,
# not app.api.routes.
from app.api import api_router


app = FastAPI(
    title="AI Placement OS API",
    description=(
        "Backend API for AI-powered placement preparation. "
        "Use the Authorize button in Swagger to authenticate "
        "protected endpoints."
    ),
    version="1.0.0",
)

register_exception_handlers(app)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# API ROUTES
# ============================================================

app.include_router(
    api_router,
    prefix="/api/v1",
)


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/")
async def root():
    return {
        "message": "AI Placement OS API is running",
        "status": "success",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
    }


# ============================================================
# DATABASE STARTUP
# ============================================================

@app.on_event("startup")
async def startup():
    """
    Create database tables if they don't already exist.

    Skipped when settings.TESTING is set (see tests/conftest.py),
    so that running the test suite never opens a connection to the
    real configured DATABASE_URL — only the isolated in-memory
    SQLite database the tests actually use.
    """
    if settings.TESTING:
        return
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ============================================================
# SHUTDOWN
# ============================================================

@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()