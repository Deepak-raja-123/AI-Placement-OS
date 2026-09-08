# tests/test_auth.py
from datetime import datetime, timedelta, timezone

from fastapi import status
from jose import jwt

from app.core.config import settings

def test_user_registration_success(client):
    payload = {
        "full_name": "Test Student",
        "email": "test.register@university.edu",
        "password": "SecurePassword123!"
    }
    response = client.post("/api/v1/auth/register", json=payload)
    # Registration creates a new resource, so 201 Created is the
    # correct status code (the route explicitly declares
    # status_code=201) — not 200.
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user_id" in data

def test_user_login_success(client):
    register_payload = {
        "full_name": "Alex Vance",
        "email": "alex.vance@university.edu",
        "password": "password123"
    }
    client.post("/api/v1/auth/register", json=register_payload)

    login_payload = {
        "email": "alex.vance@university.edu",
        "password": "password123"
    }
    # /login is the OAuth2 form-data flow (for Swagger's Authorize
    # button). The frontend and JSON clients use /login-json instead.
    response = client.post("/api/v1/auth/login-json", json=login_payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "user_id" in data

def test_user_login_failure(client):
    payload = {
        "email": "fail@example.com",
        "password": "wrongpassword"
    }
    response = client.post("/api/v1/auth/login-json", json=payload)
    # Invalid credentials are correctly reported as 401 Unauthorized
    # (see AuthService.login -> UnauthorizedException), not 400.
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_expired_jwt_returns_401(client):
    token = jwt.encode(
        {"sub": "usr_test_9999", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["message"] == "Authentication token has expired"


def test_invalid_jwt_returns_401(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["message"] == "Invalid authentication token"


def test_missing_jwt_returns_401(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED