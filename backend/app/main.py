from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.core.exceptions import register_exception_handlers

# ============================================================
# Import all models so SQLAlchemy knows about all tables
# ============================================================

from app.models.user import User
from app.models.profile import StudentProfile
from app.models.resume import ResumeAnalysis

# ============================================================
# Import API routers
# ============================================================

from app.api import api_router


# ============================================================
# Application lifespan
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    # --------------------------------------------------------
    # Create database tables
    # --------------------------------------------------------
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # --------------------------------------------------------
    # Shutdown
    # --------------------------------------------------------
    await engine.dispose()


# ============================================================
# FastAPI application
# ============================================================

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI Placement OS Backend API",
    lifespan=lifespan,
)


# ============================================================
# Register exception handlers
# ============================================================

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
# Include API routes
# ============================================================

app.include_router(api_router)


# ============================================================
# Root endpoint
# ============================================================

@app.get("/")
async def root():
    return {
        "message": "AI Placement OS API is running",
        "version": settings.VERSION,
        "docs": "/docs",
    }


# ============================================================
# Health check
# ============================================================

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AI Placement OS",
    }