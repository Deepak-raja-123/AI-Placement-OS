from fastapi import status
import pytest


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


@pytest.mark.asyncio
async def test_coding_draft_can_be_saved_per_user(client, db_session):
    from app.models.coding import CodingQuestion

    user_a = _register(client, "draft.usera@example.com", "User A")
    user_b = _register(client, "draft.userb@example.com", "User B")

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
    # db_session is an AsyncSession — commit()/refresh() are coroutines
    # and must be awaited, otherwise the INSERT is never flushed and
    # question.id stays None (which is exactly what was happening here).
    await db_session.commit()
    await db_session.refresh(question)

    save_a = client.post(
        "/api/v1/coding/save",
        headers={"Authorization": f"Bearer {user_a['access_token']}"},
        json={
            "problem_id": question.id,
            "language": "python",
            "code": "print(1 + 2)\n",
        },
    )
    assert save_a.status_code == status.HTTP_200_OK, save_a.text
    assert save_a.json()["saved"] is True

    save_b = client.post(
        "/api/v1/coding/save",
        headers={"Authorization": f"Bearer {user_b['access_token']}"},
        json={
            "problem_id": question.id,
            "language": "python",
            "code": "print(9 + 9)\n",
        },
    )
    assert save_b.status_code == status.HTTP_200_OK, save_b.text

    draft_a = client.post(
        "/api/v1/coding/save",
        headers={"Authorization": f"Bearer {user_a['access_token']}"},
        json={
            "problem_id": question.id,
            "language": "python",
            "code": "print(5 + 5)\n",
        },
    )
    assert draft_a.status_code == status.HTTP_200_OK, draft_a.text
    assert draft_a.json()["saved"] is True

    restored_a = client.get(
        f"/api/v1/coding/draft?problem_id={question.id}&language=python",
        headers={"Authorization": f"Bearer {user_a['access_token']}"},
    )
    assert restored_a.status_code == status.HTTP_200_OK, restored_a.text
    assert restored_a.json()["draft"]["code"] == "print(5 + 5)\n"

    restored_b = client.get(
        f"/api/v1/coding/draft?problem_id={question.id}&language=cpp",
        headers={"Authorization": f"Bearer {user_b['access_token']}"},
    )
    assert restored_b.status_code == status.HTTP_200_OK, restored_b.text
    assert restored_b.json()["draft"] is None
