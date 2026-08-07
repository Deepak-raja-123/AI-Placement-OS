# tests/test_mentor.py
from fastapi import status

def test_ai_mentor_chat(client, auth_headers):
    payload = {
        "message": "What should I focus on today to prepare for Zoho?",
        "conversation_history": []
    }
    response = client.post("/api/v1/mentor/chat", json=payload, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["sender"] == "ai"
    assert "reply" in data
    assert "Zoho" in data["reply"] or "recommendation" in data["reply"]
    assert "suggested_actions" in data
    assert len(data["suggested_actions"]) > 0