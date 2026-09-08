import datetime

import pytest

from app.core.jwt import create_access_token
from app.models.analytics import UserAnalyticsLog
from app.models.aptitude import AptitudeAttempt
from app.models.game import GameResult
from app.models.user import User


@pytest.mark.asyncio
async def test_user_performance_uses_real_durations_and_scopes_history(
    async_client,
    db_session,
    auth_headers,
    test_user_id,
):
    now = datetime.datetime.utcnow()
    aptitude_duration = 15 * 60
    game_duration = 30 * 1000

    db_session.add(AptitudeAttempt(
        user_id=test_user_id,
        session_id="analytics-session",
        question_id="analytics-question",
        selected_answer="A",
        correct_answer="A",
        is_correct=True,
        score=1,
        time_taken_seconds=aptitude_duration,
        answered_at=now,
    ))
    db_session.add(GameResult(
        user_id=test_user_id,
        game_type="memory",
        score=10,
        max_score=10,
        xp_earned=10,
        duration_ms=game_duration,
        attempt_id="analytics-game-attempt",
        played_at=now,
    ))
    db_session.add(UserAnalyticsLog(
        user_id=test_user_id,
        activity_type="readiness",
        readiness_score_on_date=64,
        created_at=now,
    ))
    await db_session.commit()

    response = await async_client.get(
        "/api/v1/analytics/user-performance",
        headers=auth_headers,
    )

    assert response.status_code == 200
    payload = response.json()
    today_index = now.weekday()
    assert payload["weekly_study_hours"][today_index]["hours"] == 0.26
    assert payload["readiness_history"] == [{"date": now.date().isoformat(), "score": 64}]
    assert payload["summary"]["total_study_hours"] == 0.26

    other_user = User(
        id="analytics-other-user",
        email="analytics-other-user@example.com",
        hashed_password="unused",
        full_name="Other User",
        role="student",
        is_active=True,
        is_verified=True,
    )
    db_session.add(other_user)
    await db_session.commit()

    other_response = await async_client.get(
        "/api/v1/analytics/user-performance",
        headers={
            "Authorization": f"Bearer {create_access_token(subject=other_user.id)}",
        },
    )
    assert other_response.status_code == 200
    other_payload = other_response.json()
    assert other_payload["weekly_study_hours"] == [
        {"day": day, "hours": 0} for day in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
    ]
    assert other_payload["readiness_history"] == []