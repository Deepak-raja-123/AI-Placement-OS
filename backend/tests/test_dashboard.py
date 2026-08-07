# tests/test_dashboard.py
from fastapi import status

def test_get_dashboard_summary_unauthorized(client):
    response = client.get("/api/v1/dashboard/summary")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_get_dashboard_summary_authorized(client, auth_headers):
    response = client.get("/api/v1/dashboard/summary", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "user_name" in data
    assert "dream_company" in data
    assert "readiness_score" in data
    assert data["readiness_score"]["overall"] > 0
    assert "today_tasks" in data
    assert isinstance(data["today_tasks"], list)