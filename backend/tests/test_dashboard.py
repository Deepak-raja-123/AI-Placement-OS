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
    # Field names verified against the real DashboardSummaryResponse
    # schema and the frontend's DashboardData type (services/dashboard.ts),
    # which explicitly mirrors it. There is no nested "readiness_score".
    assert "overall_readiness" in data
    assert "breakdown" in data
    assert isinstance(data["breakdown"], dict)
    assert "today_tasks" in data
    assert isinstance(data["today_tasks"], list)