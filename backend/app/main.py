from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.config import settings
from app.core.database import Base, engine

# IMPORTANT: Import all models so SQLAlchemy knows about them
from app.models.user import User

from app.core.exceptions import register_exception_handlers
from app.middleware.auth import AuthMiddleware
from app.middleware.logger import RequestLoggerMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.api import api_router


def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.add_middleware(RequestLoggerMiddleware)
    application.add_middleware(AuthMiddleware)
    application.add_middleware(
        RateLimitMiddleware,
        max_requests=120,
        window_seconds=60,
    )

    register_exception_handlers(application)

    application.include_router(api_router, prefix=settings.API_V1_STR)

    @application.on_event("startup")
    async def startup():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    @application.get("/health", tags=["Health"])
    async def health():
        return {
            "status": "online",
            "project": settings.PROJECT_NAME,
            "version": settings.VERSION,
        }

    return application


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )