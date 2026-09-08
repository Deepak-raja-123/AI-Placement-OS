import pytest

from app.services.adzuna_service import AdzunaService


@pytest.mark.parametrize(
    ("location", "expected"),
    [
        ("Dindigul", ["Dindigul", "Dindigul, Tamil Nadu"]),
        ("Tenkasi", ["Tenkasi", "Tenkasi, Tamil Nadu"]),
        ("Coimbatore", ["Coimbatore", "Coimbatore, Tamil Nadu"]),
        ("Madurai", ["Madurai", "Madurai, Tamil Nadu"]),
        ("Tiruchirappalli", ["Tiruchirappalli", "Tiruchirappalli, Tamil Nadu"]),
        ("Chennai, Tamil Nadu", ["Chennai, Tamil Nadu"]),
        ("Hyderabad", ["Hyderabad", "Hyderabad, Telangana"]),
    ],
)
def test_indian_location_queries_are_conservative(location, expected):
    assert AdzunaService()._location_queries(location) == expected


def test_unknown_location_is_not_assigned_a_state():
    assert AdzunaService()._location_queries("Springfield") == ["Springfield"]


def test_blank_location_is_preserved():
    service = AdzunaService()
    assert service._location_queries("") == [""]
    assert service._location_queries(None) == []


def test_job_market_analytics_empty_is_explicit(client, auth_headers):
    response = client.get("/api/v1/jobs/analytics", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["total_jobs"] == 0
    assert response.json()["salary"]["available"] is False


def test_job_match_returns_explainable_factors(client, auth_headers):
    response = client.post(
        "/api/v1/jobs/match",
        headers=auth_headers,
        json={
            "job": {
                "id": "job-1",
                "title": "Python Developer",
                "company": "Example",
                "location": "Coimbatore, Tamil Nadu",
                "description": "Python and SQL",
            }
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["match_score"] <= 100
    assert set(body["match_factors"]) == {"skills", "role", "experience", "location", "education"}


def test_recommendations_accept_bounded_job_collection(client, auth_headers):
    jobs = [{
        "id": "job-1",
        "title": "Python Developer",
        "company": "Example",
        "location": "Dindigul, Tamil Nadu",
        "description": "Python, SQL",
    }]
    response = client.post("/api/v1/jobs/recommendations", headers=auth_headers, json={"jobs": jobs, "limit": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_skill_gap_reports_only_detected_requirements(client, auth_headers):
    response = client.post(
        "/api/v1/jobs/skill-gap",
        headers=auth_headers,
        json={
            "job": {
                "id": "job-2",
                "title": "Cloud Engineer",
                "company": "Example",
                "location": "",
                "description": "AWS and Docker required",
            }
        },
    )
    assert response.status_code == 200
    assert response.json()["required_skills"] == ["Aws", "Docker"]
