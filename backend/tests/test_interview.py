# tests/test_interview.py
from fastapi import status

def test_start_mock_interview(client, auth_headers):
    payload = {
        "interview_type": "HR",
        "target_company": "Zoho"
    }
    response = client.post("/api/v1/interview/start", json=payload, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "session_id" in data
    assert data["target_company"] == "Zoho"
    assert "first_question" in data

def test_submit_interview_answer(client, auth_headers):
    payload = {
        "session_id": "int_sess_9921",
        "question_id": "q1",
        "user_transcript_or_text": "I built a full-stack AI platform using FastAPI and React to optimize placement readiness."
    }
    response = client.post("/api/v1/interview/submit-answer", json=payload, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "evaluation" in data
    eval_data = data["evaluation"]
    assert eval_data["grammar_score"] >= 0
    assert eval_data["confidence_score"] >= 0
    assert "ai_feedback" in eval_data