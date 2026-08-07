# tests/test_resume.py
from fastapi import status
import io

def test_resume_analysis(client, auth_headers):
    # Create dummy PDF bytes for testing upload
    dummy_file = io.BytesIO(b"%PDF-1.4 dummy pdf content for resume test")
    files = {"file": ("test_resume.pdf", dummy_file, "application/pdf")}

    response = client.post("/api/v1/resume/analyze", files=files, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "ats_score" in data
    assert data["ats_score"] >= 0
    assert "matched_keywords" in data
    assert "ai_recommendations" in data