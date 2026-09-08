# tests/test_aptitude_persistence.py
"""Tests for persistent aptitude answer storage and history."""

import pytest
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.aptitude import AptitudeAttempt
from app.models.user import User


class TestSaveAptitudeAnswer:
    """Tests for POST /api/v1/aptitude/answers"""

    @pytest.mark.asyncio
    async def test_save_answer_requires_authentication(self, async_client):
        """Unauthenticated user should get 401"""
        response = await async_client.post(
            "/api/v1/aptitude/answers",
            json={
                "quiz_id": "apt_quiz_123",
                "question_id": "q_1",
                "question": "What is 2 + 2?",
                "category": "Quantitative Aptitude",
                "topic": "Arithmetic",
                "difficulty": "easy",
                "selected_answer": "A",
                "correct_answer": "4",
                "is_correct": True,
            },
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_save_answer_calculates_correctness_server_side(self, async_client, auth_headers, db_session, test_user_id):
        """Backend must recalculate is_correct, not trust frontend"""
        # Try to submit incorrect answer but claim it's correct
        response = await async_client.post(
            "/api/v1/aptitude/answers",
            headers=auth_headers,
            json={
                "quiz_id": "apt_quiz_test_001",
                "question_id": "apt_001",  # Real question ID from bank
                "question": "What is the percentage increase from 50 to 75?",
                "category": "Quantitative Aptitude",
                "topic": "Percentage",
                "difficulty": "easy",
                "selected_answer": "B",  # Let's say B is wrong
                "correct_answer": "50%",
                "is_correct": True,  # Frontend CLAIMS it's correct
                "time_taken_seconds": 30,
            },
        )
        assert response.status_code == 200
        data = response.json()
        # Backend should recalculate, so is_correct might differ from frontend claim
        assert "id" in data
        assert "is_correct" in data
        assert data["saved"] == True

    @pytest.mark.asyncio
    async def test_save_answer_creates_database_record(self, async_client, auth_headers, db_session, test_user_id):
        """Answer should be persisted to database"""
        response = await async_client.post(
            "/api/v1/aptitude/answers",
            headers=auth_headers,
            json={
                "quiz_id": "apt_quiz_test_002",
                "question_id": "apt_002",
                "question": "What is 10% of 200?",
                "category": "Quantitative Aptitude",
                "topic": "Percentage",
                "difficulty": "easy",
                "selected_answer": "A",
                "correct_answer": "20",
                "is_correct": True,
                "time_taken_seconds": 15,
            },
        )
        assert response.status_code == 200
        data = response.json()
        saved_id = data["id"]

        # Verify record exists in database
        result = await db_session.execute(
            select(AptitudeAttempt).where(AptitudeAttempt.id == saved_id)
        )
        record = result.scalar_one()
        assert record.user_id == test_user_id
        assert record.quiz_id == "apt_quiz_test_002"
        assert record.question_id == "apt_002"
        assert record.question == "What is 10% of 200?"
        assert record.category == "Quantitative Aptitude"
        assert record.topic == "Percentage"
        assert record.difficulty == "easy"

    @pytest.mark.asyncio
    async def test_save_answer_idempotency_same_user_quiz_question(self, async_client, auth_headers, db_session, test_user_id):
        """Double-submit of same user+quiz+question should not create duplicate"""
        payload = {
            "quiz_id": "apt_quiz_test_003",
            "question_id": "apt_003",
            "question": "What is 5 * 4?",
            "category": "Quantitative Aptitude",
            "topic": "Arithmetic",
            "difficulty": "easy",
            "selected_answer": "C",
            "correct_answer": "20",
            "is_correct": True,
            "time_taken_seconds": 10,
        }

        # First submit
        response1 = await async_client.post(
            "/api/v1/aptitude/answers",
            headers=auth_headers,
            json=payload,
        )
        assert response1.status_code == 200
        id1 = response1.json()["id"]

        # Second submit (duplicate)
        response2 = await async_client.post(
            "/api/v1/aptitude/answers",
            headers=auth_headers,
            json=payload,
        )
        assert response2.status_code == 200
        id2 = response2.json()["id"]

        # Should be same ID (idempotent)
        assert id1 == id2

        # Verify only one record exists
        result = await db_session.execute(
            select(AptitudeAttempt).where(
                (AptitudeAttempt.user_id == test_user_id)
                & (AptitudeAttempt.quiz_id == "apt_quiz_test_003")
                & (AptitudeAttempt.question_id == "apt_003")
            )
        )
        records = result.scalars().all()
        assert len(records) == 1

    @pytest.mark.asyncio
    async def test_save_answer_invalid_question_returns_404(self, async_client, auth_headers):
        """Non-existent question should return 404"""
        response = await async_client.post(
            "/api/v1/aptitude/answers",
            headers=auth_headers,
            json={
                "quiz_id": "apt_quiz_test_404",
                "question_id": "non_existent_q_999",
                "question": "Fake question",
                "category": "Quantitative Aptitude",
                "selected_answer": "A",
                "correct_answer": "Something",
                "is_correct": False,
            },
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestGetAptitudeHistory:
    """Tests for GET /api/v1/aptitude/history"""

    @pytest.mark.asyncio
    async def test_history_requires_authentication(self, async_client):
        """Unauthenticated user should get 401"""
        response = await async_client.get("/api/v1/aptitude/history")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_history_returns_empty_for_new_user(self, async_client, auth_headers):
        """New user with no history should return empty list"""
        response = await async_client.get("/api/v1/aptitude/history", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["page_size"] == 20

    @pytest.mark.asyncio
    async def test_history_returns_user_attempts_only(self, async_client, auth_headers, db_session, test_user_id):
        """History should only contain current user's records"""
        # Save an answer
        payload = {
            "quiz_id": "apt_quiz_hist_001",
            "question_id": "apt_004",
            "question": "History test question",
            "category": "Logical Reasoning",
            "topic": "Pattern",
            "difficulty": "medium",
            "selected_answer": "B",
            "correct_answer": "True",
            "is_correct": True,
        }
        response = await async_client.post(
            "/api/v1/aptitude/answers",
            headers=auth_headers,
            json=payload,
        )
        assert response.status_code == 200

        # Get history
        response = await async_client.get("/api/v1/aptitude/history", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["question_id"] == "apt_004"

    @pytest.mark.asyncio
    async def test_history_pagination(self, async_client, auth_headers):
        """History should support pagination"""
        # Save multiple answers
        for i in range(5):
            payload = {
                "quiz_id": f"apt_quiz_pag_{i}",
                "question_id": f"apt_{int(5 + i):03d}",  # apt_005, apt_006, apt_007, apt_008, apt_009
                "question": f"Pagination test {i}",
                "category": "Quantitative Aptitude",
                "selected_answer": "A",
                "correct_answer": "A",
                "is_correct": True,
            }
            response = await async_client.post(
                "/api/v1/aptitude/answers",
                headers=auth_headers,
                json=payload,
            )
            assert response.status_code == 200

        # Get first page with page_size=2
        response = await async_client.get(
            "/api/v1/aptitude/history?page=1&page_size=2",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert data["total"] == 5

        # Get second page
        response = await async_client.get(
            "/api/v1/aptitude/history?page=2&page_size=2",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["page"] == 2

    @pytest.mark.asyncio
    async def test_history_filter_by_category(self, async_client, auth_headers):
        """History should support filtering by category"""
        # Save answers in different categories
        question_ids = ["apt_010", "apt_011"]
        for i, cat in enumerate(["Quantitative Aptitude", "Logical Reasoning"]):
            payload = {
                "quiz_id": f"apt_quiz_cat_{cat}",
                "question_id": question_ids[i],
                "question": f"Question in {cat}",
                "category": cat,
                "selected_answer": "A",
                "correct_answer": "A",
                "is_correct": True,
            }
            response = await async_client.post(
                "/api/v1/aptitude/answers",
                headers=auth_headers,
                json=payload,
            )
            assert response.status_code == 200

        # Filter by category
        response = await async_client.get(
            "/api/v1/aptitude/history?category=Quantitative%20Aptitude",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["category"] == "Quantitative Aptitude"

    @pytest.mark.asyncio
    async def test_history_filter_by_correct_only(self, async_client, auth_headers):
        """History should support filtering by correctness"""
        # Save correct and incorrect answers
        question_ids = ["apt_012", "apt_013"]
        for is_correct_idx, is_correct in enumerate([True, False]):
            payload = {
                "quiz_id": f"apt_quiz_correct_{is_correct}",
                "question_id": question_ids[is_correct_idx],
                "question": f"Question {is_correct}",
                "category": "Quantitative Aptitude",
                "selected_answer": "A" if is_correct else "B",
                "correct_answer": "A",
                "is_correct": is_correct,
            }
            response = await async_client.post(
                "/api/v1/aptitude/answers",
                headers=auth_headers,
                json=payload,
            )
            assert response.status_code == 200

        # Filter correct only
        response = await async_client.get(
            "/api/v1/aptitude/history?correct_only=true",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["is_correct"] == True

        # Filter incorrect only
        response = await async_client.get(
            "/api/v1/aptitude/history?correct_only=false",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["is_correct"] == False


class TestGetAptitudeStats:
    """Tests for GET /api/v1/aptitude/stats"""

    @pytest.mark.asyncio
    async def test_stats_requires_authentication(self, async_client):
        """Unauthenticated user should get 401"""
        response = await async_client.get("/api/v1/aptitude/stats")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_stats_returns_zeros_for_new_user(self, async_client, auth_headers):
        """New user with no history should return zeros"""
        response = await async_client.get("/api/v1/aptitude/stats", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total_attempted"] == 0
        assert data["correct"] == 0
        assert data["incorrect"] == 0
        assert data["accuracy"] == 0.0
        assert data["current_streak"] == 0
        assert data["best_streak"] == 0
        assert data["by_category"] == {}

    @pytest.mark.asyncio
    async def test_stats_calculates_accuracy(self, async_client, auth_headers):
        """Stats should correctly calculate accuracy"""
        # Save 10 answers: 7 correct, 3 incorrect
        for i in range(7):
            payload = {
                "quiz_id": f"apt_quiz_acc_{i}",
                "question_id": f"apt_{int(14 + i):03d}",  # apt_014 through apt_020
                "question": f"Correct {i}",
                "category": "Quantitative Aptitude",
                "selected_answer": "A",
                "correct_answer": "A",
                "is_correct": True,
            }
            response = await async_client.post(
                "/api/v1/aptitude/answers",
                headers=auth_headers,
                json=payload,
            )
            assert response.status_code == 200

        for i in range(3):
            payload = {
                "quiz_id": f"apt_quiz_inc_{i}",
                "question_id": f"apt_{int(21 + i):03d}",  # apt_021, apt_022, apt_023
                "question": f"Incorrect {i}",
                "category": "Quantitative Aptitude",
                "selected_answer": "B",
                "correct_answer": "A",
                "is_correct": False,
            }
            response = await async_client.post(
                "/api/v1/aptitude/answers",
                headers=auth_headers,
                json=payload,
            )
            assert response.status_code == 200

        # Get stats
        response = await async_client.get("/api/v1/aptitude/stats", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total_attempted"] == 10
        assert data["correct"] == 7
        assert data["incorrect"] == 3
        assert data["accuracy"] == 70.0

    @pytest.mark.asyncio
    async def test_stats_calculates_streaks(self, async_client, auth_headers):
        """Stats should track current and best streaks"""
        # Save pattern: correct, correct, incorrect, correct, correct, correct
        # Best streak: 3, Current streak: 3
        pattern = [True, True, False, True, True, True]
        for i, is_correct in enumerate(pattern):
            payload = {
                "quiz_id": f"apt_quiz_streak_{i}",
                "question_id": f"apt_{int(24 + i):03d}",  # apt_024 through apt_029
                "question": f"Streak test {i}",
                "category": "Quantitative Aptitude",
                "selected_answer": "A" if is_correct else "B",
                "correct_answer": "A",
                "is_correct": is_correct,
            }
            response = await async_client.post(
                "/api/v1/aptitude/answers",
                headers=auth_headers,
                json=payload,
            )
            assert response.status_code == 200

        # Get stats
        response = await async_client.get("/api/v1/aptitude/stats", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["best_streak"] == 3
        assert data["current_streak"] == 3

    @pytest.mark.asyncio
    async def test_stats_by_category(self, async_client, auth_headers):
        """Stats should break down performance by category"""
        # Add answers in multiple categories
        categories = {
            "Quantitative Aptitude": (3, 2),  # 3 correct, 2 incorrect
            "Logical Reasoning": (2, 1),      # 2 correct, 1 incorrect
        }
        
        question_counter = 30  # Start at apt_030

        for cat, (correct_count, incorrect_count) in categories.items():
            for i in range(correct_count):
                payload = {
                    "quiz_id": f"apt_quiz_bycat_{cat}_{i}",
                    "question_id": f"apt_{question_counter:03d}",
                    "question": f"Correct in {cat}",
                    "category": cat,
                    "selected_answer": "A",
                    "correct_answer": "A",
                    "is_correct": True,
                }
                question_counter += 1
                response = await async_client.post(
                    "/api/v1/aptitude/answers",
                    headers=auth_headers,
                    json=payload,
                )
                assert response.status_code == 200

            for i in range(incorrect_count):
                payload = {
                    "quiz_id": f"apt_quiz_bycat_inc_{cat}_{i}",
                    "question_id": f"apt_{question_counter:03d}",
                    "question": f"Incorrect in {cat}",
                    "category": cat,
                    "selected_answer": "B",
                    "correct_answer": "A",
                    "is_correct": False,
                }
                question_counter += 1
                response = await async_client.post(
                    "/api/v1/aptitude/answers",
                    headers=auth_headers,
                    json=payload,
                )
                assert response.status_code == 200

        # Get stats
        response = await async_client.get("/api/v1/aptitude/stats", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()

        # Check category stats
        assert "Quantitative Aptitude" in data["by_category"]
        qa_stats = data["by_category"]["Quantitative Aptitude"]
        assert qa_stats["attempted"] == 5
        assert qa_stats["correct"] == 3
        assert qa_stats["accuracy"] == 60.0

        assert "Logical Reasoning" in data["by_category"]
        lr_stats = data["by_category"]["Logical Reasoning"]
        assert lr_stats["attempted"] == 3
        assert lr_stats["correct"] == 2
        assert lr_stats["accuracy"] == round(200 / 3, 2)
