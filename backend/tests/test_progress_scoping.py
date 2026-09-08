from fastapi import status
import pytest

from app.models.coding import CodingQuestion


def _register(client, email, name="Student"):
    payload = {
        "full_name": name,
        "email": email,
        "password": "SecurePassword123!",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    # Registration returns 201 Created, not 200 (see AuthService.register).
    assert response.status_code == status.HTTP_201_CREATED, response.text
    return response.json()


def _login(client, email):
    payload = {"username": email, "password": "SecurePassword123!"}
    response = client.post("/api/v1/auth/login", data=payload)
    assert response.status_code == status.HTTP_200_OK, response.text
    return response.json()


@pytest.mark.asyncio
async def test_user_progress_is_isolated(client, db_session):
    user_a = _register(client, "usera.progress@example.com", "User A")
    user_b = _register(client, "userb.progress@example.com", "User B")

    token_a = user_a["access_token"]
    token_b = user_b["access_token"]

    question = CodingQuestion(
        title="Sum Two Numbers",
        description="Return the sum of two integers.",
        difficulty="Easy",
        topic="Arrays",
        company_tags=[],
        sample_test_cases=[{"input": "1 2\n", "expected_output": "3\n"}],
        hidden_test_cases=[],
        hints=[],
        starter_code={"python": "def solve():\n    pass\n"},
        xp_reward=25,
        estimated_minutes=10,
    )
    db_session.add(question)
    # db_session is an AsyncSession — commit()/refresh() must be
    # awaited, otherwise question.id stays None until some unrelated
    # endpoint call happens to flush the session as a side effect.
    await db_session.commit()
    await db_session.refresh(question)

    quiz = client.get(
        "/api/v1/aptitude/daily-quiz",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert quiz.status_code == status.HTTP_200_OK, quiz.text
    quiz_data = quiz.json()
    assert quiz_data["questions"]
    aptitude_question = quiz_data["questions"][0]

    answer = client.post(
        "/api/v1/aptitude/answer",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "quiz_id": quiz_data["quiz_id"],
            "question_id": aptitude_question["id"],
            "answer": "A",
        },
    )
    assert answer.status_code == status.HTTP_200_OK, answer.text

    code_payload = {
        "language": "python",
        "code": "a, b = map(int, input().split())\nprint(a + b)\n",
        "problem_id": question.id,
    }
    submission = client.post(
        "/api/v1/coding/execute",
        headers={"Authorization": f"Bearer {token_a}"},
        json=code_payload,
    )
    assert submission.status_code == status.HTTP_200_OK, submission.text

    user_a_progress = client.get(
        "/api/v1/aptitude/progress",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    user_b_progress = client.get(
        "/api/v1/aptitude/progress",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert user_a_progress.status_code == status.HTTP_200_OK, user_a_progress.text
    assert user_b_progress.status_code == status.HTTP_200_OK, user_b_progress.text
    assert user_a_progress.json()["questions_attempted"] >= 1
    assert user_b_progress.json()["questions_attempted"] == 0

    user_a_coding_progress = client.get(
        "/api/v1/coding/progress",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    user_b_coding_progress = client.get(
        "/api/v1/coding/progress",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert user_a_coding_progress.status_code == status.HTTP_200_OK, user_a_coding_progress.text
    assert user_b_coding_progress.status_code == status.HTTP_200_OK, user_b_coding_progress.text
    assert user_a_coding_progress.json()["problems_attempted"] >= 1
    assert user_b_coding_progress.json()["problems_attempted"] == 0
    assert user_b_coding_progress.json()["completed_problems"] == 0

    history = client.get(
        "/api/v1/aptitude/history",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    other_history = client.get(
        "/api/v1/aptitude/history",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert history.status_code == status.HTTP_200_OK, history.text
    assert other_history.status_code == status.HTTP_200_OK, other_history.text
    assert len(history.json()) >= 1
    assert other_history.json() == []
