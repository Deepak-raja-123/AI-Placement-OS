# tests/test_auth.py
from fastapi import status

def test_user_registration_success(client):
    payload = {
        "full_name": "Test Student",
        "email": "test.register@university.edu",
        "password": "SecurePassword123!"
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user_id" in data

def test_user_login_success(client):
    payload = {
        "email": "alex.vance@university.edu",
        "password": "password123"
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "user_id" in data

def test_user_login_failure(client):
    payload = {
        "email": "fail@example.com",
        "password": "wrongpassword"
    }
    response = client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == status.HTTP_400_BAD_REQUEST