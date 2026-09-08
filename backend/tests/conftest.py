# backend/tests/conftest.py

import os

# Must be set before `app.main` (and therefore app.core.config.settings)
# is imported, so that the startup event skips creating tables on the
# real production database engine and only ever touches the isolated
# in-memory SQLite database configured below.
os.environ.setdefault("TESTING", "true")
os.environ.setdefault("SECRET_KEY", "test-only-secret-key")
os.environ.setdefault("GEMINI_API_KEY", "test-only-key")

import asyncio
import pytest
from typing import AsyncGenerator, Generator
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_async_db
from app.core.jwt import create_access_token

# --------------------------------------------------------------------------
# In-Memory SQLite Database Setup for Fast, Isolated Unit/Integration Tests
# --------------------------------------------------------------------------
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine_test = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

AsyncSessionTestLocal = async_sessionmaker(
    bind=engine_test,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# --------------------------------------------------------------------------
# Pytest Async Event Loop & DB Tables Lifecycle Fixtures
# --------------------------------------------------------------------------
@pytest.fixture(scope="session")
def event_loop():
    """Creates a single event loop for the entire test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

import pytest_asyncio

@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database():
    """Creates all database tables before test session starts and drops them after."""
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provides an isolated database session for a single test function."""
    async with AsyncSessionTestLocal() as session:
        yield session
        await session.rollback()

@pytest.fixture(autouse=True)
def override_get_db(db_session: AsyncSession):
    """Overrides the FastAPI get_async_db dependency with test database session."""
    async def _get_test_db():
        yield db_session

    app.dependency_overrides[get_async_db] = _get_test_db
    yield
    app.dependency_overrides.clear()

# --------------------------------------------------------------------------
# HTTP Test Client Fixtures (Sync & Async)
# --------------------------------------------------------------------------
@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Synchronous TestClient fixture for endpoint testing."""
    with TestClient(app) as test_client:
        yield test_client

@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Asynchronous HTTPX client for testing async routes."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver"
    ) as ac:
        yield ac

# --------------------------------------------------------------------------
# User & JWT Authentication Header Fixtures
# --------------------------------------------------------------------------
import uuid

@pytest.fixture
def test_user_id(request) -> str:
    """Fixture returning a unique mock user ID per test."""
    # Use test name + UUID to ensure uniqueness
    test_name = request.node.name if hasattr(request, 'node') else 'unknown'
    unique_suffix = str(uuid.uuid4())[:8]
    return f"usr_test_{test_name}_{unique_suffix}"

@pytest.fixture
def test_user_email(test_user_id: str) -> str:
    """Fixture returning a unique mock user email."""
    return f"{test_user_id}@university.edu"

@pytest_asyncio.fixture
async def auth_headers(
    db_session: AsyncSession,
    test_user_id: str,
    test_user_email: str,
) -> dict:
    """
    Returns an Authorization header containing a valid Student Bearer
    JWT token AND ensures a matching User row exists in the test
    database — get_current_user looks the subject up by ID and
    rejects tokens for users that don't exist, so a JWT alone isn't
    enough to authenticate against real protected endpoints.

    Uses get-or-create: engine_test is a single shared in-memory
    SQLite connection (StaticPool) for the whole test session, so a
    row committed by one test is still there for the next one, and
    unconditionally inserting again would raise a duplicate primary
    key IntegrityError.
    """
    from sqlalchemy import select
    from app.models.user import User

    existing = await db_session.execute(
        select(User).where(User.id == test_user_id)
    )
    if existing.scalar_one_or_none() is None:
        user = User(
            id=test_user_id,
            email=test_user_email,
            hashed_password="unused-in-tests",
            full_name="Test Student",
            role="student",
            is_active=True,
            is_verified=True,
        )
        db_session.add(user)
        await db_session.commit()

    token = create_access_token(
        subject=test_user_id,
        extra_data={"email": test_user_email, "role": "student"}
    )
    return {"Authorization": f"Bearer {token}"}

@pytest_asyncio.fixture
async def admin_auth_headers(db_session: AsyncSession) -> dict:
    """Returns an Authorization header containing a valid Admin Bearer
    JWT token AND ensures a matching admin User row exists (see
    auth_headers for why get-or-create is necessary)."""
    from sqlalchemy import select
    from app.models.user import User

    admin_id = "usr_admin_001"
    admin_email = "admin@placementos.com"

    existing = await db_session.execute(
        select(User).where(User.id == admin_id)
    )
    if existing.scalar_one_or_none() is None:
        admin = User(
            id=admin_id,
            email=admin_email,
            hashed_password="unused-in-tests",
            full_name="Test Admin",
            role="admin",
            is_active=True,
            is_verified=True,
        )
        db_session.add(admin)
        await db_session.commit()

    token = create_access_token(
        subject=admin_id,
        extra_data={"email": admin_email, "role": "admin"}
    )
    return {"Authorization": f"Bearer {token}"}