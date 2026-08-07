# backend/tests/conftest.py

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

@pytest.fixture(scope="session", autouse=True)
async def prepare_database():
    """Creates all database tables before test session starts and drops them after."""
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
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

@pytest.fixture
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
@pytest.fixture
def test_user_id() -> str:
    """Fixture returning a standard mock user ID."""
    return "usr_test_9999"

@pytest.fixture
def test_user_email() -> str:
    """Fixture returning a standard mock user email."""
    return "student.test@university.edu"

@pytest.fixture
def auth_headers(test_user_id: str, test_user_email: str) -> dict:
    """Returns Authorization header containing a valid Student Bearer JWT token."""
    token = create_access_token(
        subject=test_user_id,
        extra_data={"email": test_user_email, "role": "student"}
    )
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_auth_headers() -> dict:
    """Returns Authorization header containing a valid Admin Bearer JWT token."""
    token = create_access_token(
        subject="usr_admin_001",
        extra_data={"email": "admin@placementos.com", "role": "admin"}
    )
    return {"Authorization": f"Bearer {token}"}