import json
import logging
import random
import uuid
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)
QUESTION_BANK_PATH = Path(__file__).resolve().parents[2] / "data" / "aptitude_questions.json"
VALID_OPTIONS = {"A", "B", "C", "D"}


class AptitudeService:
    def __init__(self) -> None:
        self._question_bank: list[dict[str, Any]] | None = None
        self._sessions: dict[tuple[str, str], dict[str, Any]] = {}

    def _load_question_bank(self) -> list[dict[str, Any]]:
        if self._question_bank is not None:
            return self._question_bank
        try:
            raw_questions = json.loads(QUESTION_BANK_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            logger.error("Unable to load aptitude question bank: %s", error)
            self._question_bank = []
            return self._question_bank

        questions: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        seen_text: set[str] = set()
        for record in raw_questions if isinstance(raw_questions, list) else []:
            if not isinstance(record, dict):
                logger.warning("Ignoring non-object aptitude record")
                continue
            question_id = record.get("id")
            question_text = record.get("question")
            options = record.get("options")
            correct_option = record.get("correct_option")
            if (
                not isinstance(question_id, str)
                or not question_id
                or question_id in seen_ids
                or not isinstance(question_text, str)
                or not question_text.strip()
                or question_text in seen_text
                or not isinstance(options, list)
                or len(options) != 4
                or not all(isinstance(option, str) for option in options)
                or correct_option not in VALID_OPTIONS
            ):
                logger.warning("Ignoring invalid aptitude record: %s", question_id)
                continue
            seen_ids.add(question_id)
            seen_text.add(question_text)
            questions.append(record)

        self._question_bank = questions
        logger.info("Loaded %d aptitude questions from %s", len(questions), QUESTION_BANK_PATH)
        return questions

    @staticmethod
    def _public_question(question: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": question["id"],
            "category": question["category"],
            "topic": question.get("topic"),
            "difficulty": question.get("difficulty"),
            "question": question["question"],
            "options": question["options"],
        }

    def start_session(self, user_id: str) -> dict[str, Any]:
        questions = self._load_question_bank()
        quiz_id = f"apt_quiz_{uuid.uuid4().hex}"
        session = {"shown_question_ids": set(), "current_question_id": None}
        self._sessions[(user_id, quiz_id)] = session
        question = self._next_question(session, questions)
        return {"quiz_id": quiz_id, "questions": [self._public_question(question)] if question else []}

    def submit_answer(self, user_id: str, quiz_id: str, question_id: str, answer: str) -> dict[str, Any]:
        questions = self._load_question_bank()
        session = self._sessions.get((user_id, quiz_id))
        if session is None:
            raise ValueError("Aptitude session was not found or has expired.")
        if session["current_question_id"] != question_id:
            raise ValueError("The submitted question is not the current question.")
        question = next((item for item in questions if item["id"] == question_id), None)
        if question is None:
            raise ValueError("Aptitude question was not found.")

        normalized_answer = answer.strip().upper()
        is_correct = (
            normalized_answer == question["correct_option"]
            if normalized_answer in VALID_OPTIONS
            else normalized_answer == question["correct_answer"].strip().upper()
        )
        next_question = self._next_question(session, questions)
        return {
            "correct": is_correct,
            "correct_answer": question["correct_answer"],
            "correct_option": question["correct_option"],
            "explanation": question.get("explanation"),
            "next_question": self._public_question(next_question) if next_question else None,
        }

    @staticmethod
    def _next_question(session: dict[str, Any], questions: list[dict[str, Any]]) -> dict[str, Any] | None:
        available = [q for q in questions if q["id"] not in session["shown_question_ids"]]
        if not available:
            session["current_question_id"] = None
            return None
        question = random.choice(available)
        session["shown_question_ids"].add(question["id"])
        session["current_question_id"] = question["id"]
        return question


aptitude_service = AptitudeService()
