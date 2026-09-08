import pytest
from sqlalchemy import select

from app.models.game import GameResult
from app.models.user import User
from app.api.routes.profile_connections import _challenge_for_date
import datetime


@pytest.mark.asyncio
async def test_games_round_persists_and_awards_capped_xp(async_client, auth_headers, db_session, test_user_id):
    catalog_response = await async_client.get("/api/v1/games", headers=auth_headers)
    assert catalog_response.status_code == 200
    assert len(catalog_response.json()["games"]) == 4  # code-recall, aptitude-blitz, interview-sprint, connections

    result_response = await async_client.post(
        "/api/v1/games/results",
        headers=auth_headers,
        json={
            "game_type": "code-recall",
            "score": 4,
            "max_score": 5,
            "duration_ms": 4200,
            "attempt_id": "test-round-0001",
        },
    )

    assert result_response.status_code == 200
    payload = result_response.json()
    assert payload["xp_earned"] == 20
    assert payload["total_xp"] == 20

    stored = await db_session.scalar(select(GameResult).where(GameResult.user_id == test_user_id))
    user = await db_session.scalar(select(User).where(User.id == test_user_id))
    assert stored is not None
    assert stored.score == 4
    assert user is not None and user.xp == 20


@pytest.mark.asyncio
async def test_games_reject_invalid_score(async_client, auth_headers):
    response = await async_client.post(
        "/api/v1/games/results",
        headers=auth_headers,
        json={
            "game_type": "code-recall",
            "score": 6,
            "max_score": 5,
            "duration_ms": 100,
            "attempt_id": "invalid-round-01",
        },
    )

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_connection_challenge_hides_answers_and_rejects_unknown_profiles(async_client, auth_headers):
    response = await async_client.get("/api/v1/games/connections/today", headers=auth_headers)
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["profiles"]) == 6
    assert all("recommended" not in profile for profile in payload["profiles"])

    completion = await async_client.post(
        "/api/v1/games/connections/complete",
        headers=auth_headers,
        json={"challenge_id": payload["challenge_id"], "selected_profile_ids": ["unknown", "also-unknown", "nope"], "duration_seconds": 12, "attempt_id": "connection-invalid-01"},
    )
    assert completion.status_code == 400


@pytest.mark.asyncio
async def test_connection_challenge_awards_xp_for_server_known_matches(async_client, auth_headers):
    today = datetime.date.today()
    challenge_id, profiles = _challenge_for_date(today)
    selected = [profile["id"] for profile in profiles if profile["recommended"]]
    response = await async_client.post(
        "/api/v1/games/connections/complete",
        headers=auth_headers,
        json={"challenge_id": challenge_id, "selected_profile_ids": selected, "duration_seconds": 12, "attempt_id": "connection-valid-01"},
    )
    assert response.status_code == 200
    assert response.json()["score"] == 100
    assert response.json()["xp_earned"] == 75
