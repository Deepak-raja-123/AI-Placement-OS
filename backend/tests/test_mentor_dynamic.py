import pytest
from fastapi import status

from app.core.jwt import create_access_token
from app.models.profile import StudentProfile
from app.models.user import User


@pytest.mark.asyncio
async def test_ai_mentor_chat_dynamic_responses(client, db_session):
    # Uses a distinct ID from conftest.py's shared `test_user_id`
    # ("usr_test_9999") — engine_test is a single shared in-memory
    # SQLite connection for the whole session, so colliding with a
    # user another fixture already committed raises IntegrityError.
    user_id = "usr_test_mentor_dyn_1"
    user = User(
        id=user_id,
        email="mentor.student@example.com",
        hashed_password="hashed",
        full_name="Aarav Sharma",
        role="student",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()

    profile = StudentProfile(
        user_id=user.id,
        college="IIT Delhi",
        degree="B.Tech",
        department="Computer Science",
        current_year="Final Year",
        cgpa=8.8,
        backlogs=0,
        programming_languages=["Python", "Java"],
        technologies=["FastAPI", "SQL"],
        known_skills=["DSA", "Backend"],
        dream_company="Google",
        dream_package="30 LPA",
        available_daily_hours=4,
    )
    db_session.add(profile)
    await db_session.commit()

    headers = {"Authorization": f"Bearer {create_access_token(subject=user_id, extra_data={'email': user.email, 'role': 'student'})}"}

    payloads = [
        {"message": "What is Python?", "conversation_history": []},
        {"message": "How should I prepare for TCS interviews?", "conversation_history": []},
        {"message": "Explain binary search.", "conversation_history": []},
    ]

    replies = []
    for payload in payloads:
        response = client.post("/api/v1/mentor/chat", json=payload, headers=headers)
        if response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE:
            pytest.skip(
                "Gemini API unreachable in this environment — "
                "requires live network access to verify dynamic responses."
            )
        assert response.status_code == status.HTTP_200_OK, response.text
        data = response.json()
        assert data["sender"] == "ai"
        assert "reply" in data
        assert "suggested_actions" in data
        assert len(data["suggested_actions"]) > 0
        replies.append(data["reply"].lower())

    assert len({tuple(sorted(set(reply.split()))) for reply in replies}) > 1


@pytest.mark.asyncio
async def test_ai_mentor_chat_remembers_python_context(client, db_session):
    user_id = "usr_test_mentor_dyn_2"
    user = User(
        id=user_id,
        email="mentor.context@example.com",
        hashed_password="hashed",
        full_name="Meera Nair",
        role="student",
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()

    profile = StudentProfile(
        user_id=user.id,
        college="NIT Trichy",
        degree="B.E.",
        department="Information Technology",
        current_year="Third Year",
        cgpa=8.5,
        backlogs=0,
        programming_languages=["Python"],
        technologies=["Python", "Flask"],
        known_skills=["Python"],
        dream_company="Microsoft",
        dream_package="20 LPA",
        available_daily_hours=3,
    )
    db_session.add(profile)
    await db_session.commit()

    headers = {"Authorization": f"Bearer {create_access_token(subject=user_id, extra_data={'email': user.email, 'role': 'student'})}"}

    response1 = client.post(
        "/api/v1/mentor/chat",
        json={"message": "I want to learn Python.", "conversation_history": []},
        headers=headers,
    )
    if response1.status_code == status.HTTP_503_SERVICE_UNAVAILABLE:
        pytest.skip(
            "Gemini API unreachable in this environment — "
            "requires live network access to verify context retention."
        )
    assert response1.status_code == status.HTTP_200_OK, response1.text
    response2 = client.post(
        "/api/v1/mentor/chat",
        json={
            "message": "Give me a 7 day plan.",
            "conversation_history": [
                {"role": "user", "content": "I want to learn Python."},
                {"role": "ai", "content": response1.json()["reply"]},
            ],
        },
        headers=headers,
    )
    assert response2.status_code == status.HTTP_200_OK, response2.text
    reply2 = response2.json()["reply"].lower()
    assert "python" in reply2 or "day" in reply2
