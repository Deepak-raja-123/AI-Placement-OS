"""Tests for the aptitude hint endpoint (POST /api/v1/aptitude/hint).

Uses the same in-memory SQLite + JWT infrastructure from conftest.py.
Gemini is mocked so no real API key is needed during CI.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Helper: minimal valid hint payload
# ---------------------------------------------------------------------------
VALID_PAYLOAD = {
    "question": "If 25% of a number is 75, what is the number?",
    "options": ["200", "300", "400", "150"],
    "category": "Quantitative Aptitude",
    "difficulty": "Easy",
    "selected_answer": None,
}

MOCK_HINT_RESPONSE = {
    "hint": "Think about what percentage means in terms of fractions.",
    "concept": "Percentage",
    "next_step": "Set up the equation: 0.25 × x = 75 and solve for x.",
    "difficulty": "Easy",
}


# ---------------------------------------------------------------------------
# Auth required
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_requires_authentication(async_client):
    """Unauthenticated request must return 401."""
    response = await async_client.post("/api/v1/aptitude/hint", json=VALID_PAYLOAD)
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_rejects_empty_question(async_client, auth_headers):
    """A too-short question field should return 422."""
    bad_payload = {**VALID_PAYLOAD, "question": "Hi"}  # < 5 chars
    response = await async_client.post(
        "/api/v1/aptitude/hint", json=bad_payload, headers=auth_headers
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_hint_rejects_single_option(async_client, auth_headers):
    """Fewer than 2 options must return 422."""
    bad_payload = {**VALID_PAYLOAD, "options": ["Only one"]}
    response = await async_client.post(
        "/api/v1/aptitude/hint", json=bad_payload, headers=auth_headers
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_hint_rejects_too_long_question(async_client, auth_headers):
    """A question exceeding 800 chars must return 422."""
    bad_payload = {**VALID_PAYLOAD, "question": "A" * 801}
    response = await async_client.post(
        "/api/v1/aptitude/hint", json=bad_payload, headers=auth_headers
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Successful hint (Gemini mocked)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_returns_structured_hint(async_client, auth_headers):
    """A valid authenticated request with mocked Gemini returns hint JSON."""
    mock_response = MagicMock()
    mock_response.text = (
        '{"hint": "Think about what percentage means.", '
        '"concept": "Percentage", '
        '"next_step": "Set up 0.25 × x = 75.", '
        '"difficulty": "Easy"}'
    )

    with patch(
        "app.services.aptitude_hint_service.aptitude_hint_service.generate_hint",
        new_callable=AsyncMock,
        return_value=MOCK_HINT_RESPONSE,
    ):
        response = await async_client.post(
            "/api/v1/aptitude/hint", json=VALID_PAYLOAD, headers=auth_headers
        )

    assert response.status_code == 200
    data = response.json()
    assert "hint" in data
    assert "concept" in data
    assert "next_step" in data
    assert "difficulty" in data

    # Security: correct answer must never appear in any field
    answer_keywords = ["the answer is", "correct answer is", "correct option is"]
    combined = " ".join(str(v) for v in data.values()).lower()
    for kw in answer_keywords:
        assert kw not in combined, f"Hint response leaked answer keyword: {kw!r}"


# ---------------------------------------------------------------------------
# Gemini service unavailable → 503
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_503_when_gemini_fails(async_client, auth_headers):
    """RuntimeError from the hint service maps to 503."""
    with patch(
        "app.services.aptitude_hint_service.aptitude_hint_service.generate_hint",
        new_callable=AsyncMock,
        side_effect=RuntimeError("Gemini is down"),
    ):
        response = await async_client.post(
            "/api/v1/aptitude/hint", json=VALID_PAYLOAD, headers=auth_headers
        )

    assert response.status_code == 503
    assert "unavailable" in response.json()["detail"].lower()


# ---------------------------------------------------------------------------
# ValueError (bad config) → 400
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_400_when_value_error(async_client, auth_headers):
    """ValueError from the hint service (e.g. missing API key) maps to 400."""
    with patch(
        "app.services.aptitude_hint_service.aptitude_hint_service.generate_hint",
        new_callable=AsyncMock,
        side_effect=ValueError("Gemini API key is not configured."),
    ):
        response = await async_client.post(
            "/api/v1/aptitude/hint", json=VALID_PAYLOAD, headers=auth_headers
        )

    assert response.status_code == 400


# ---------------------------------------------------------------------------
# Optional fields are truly optional
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_accepts_minimal_payload(async_client, auth_headers):
    """Only question + options are required; others are optional."""
    minimal = {
        "question": "What is the LCM of 4 and 6?",
        "options": ["12", "24", "8", "6"],
    }
    with patch(
        "app.services.aptitude_hint_service.aptitude_hint_service.generate_hint",
        new_callable=AsyncMock,
        return_value=MOCK_HINT_RESPONSE,
    ):
        response = await async_client.post(
            "/api/v1/aptitude/hint", json=minimal, headers=auth_headers
        )

    assert response.status_code == 200


# ---------------------------------------------------------------------------
# Gemini key must NOT appear in response
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hint_response_does_not_contain_api_key(async_client, auth_headers):
    """The GEMINI_API_KEY must never appear in any API response."""
    from app.core.config import settings

    with patch(
        "app.services.aptitude_hint_service.aptitude_hint_service.generate_hint",
        new_callable=AsyncMock,
        return_value=MOCK_HINT_RESPONSE,
    ):
        response = await async_client.post(
            "/api/v1/aptitude/hint", json=VALID_PAYLOAD, headers=auth_headers
        )

    response_text = response.text
    if settings.GEMINI_API_KEY:
        assert settings.GEMINI_API_KEY not in response_text, "API key leaked in response!"
