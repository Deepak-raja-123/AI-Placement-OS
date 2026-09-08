# backend/app/services/interview_service.py

import json
import random
import uuid
from pathlib import Path
from typing import Any, Dict, List

from google import genai

from app.core.config import settings
from app.core.logging import logger


# ============================================================
# Interview Question Dataset
# ============================================================

DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "interview_questions.json"
)


# ============================================================
# In-memory interview sessions
# ============================================================

INTERVIEW_SESSIONS: Dict[str, Dict[str, Any]] = {}


# ============================================================
# Trivially-invalid answer patterns
# ============================================================

_TRIVIAL_ANSWERS = {
    "no", "nope", "ok", "okay", "yes", "yeah",
    "i don't know", "i dont know", "idk", "no idea",
    "not sure", "don't know", "dont know", "nothing",
    "n/a", "na", "nil", "none",
}


def _is_trivial_answer(answer: str) -> bool:
    """Return True if the answer is obviously invalid/empty."""
    stripped = answer.strip().lower().rstrip(".")
    return stripped in _TRIVIAL_ANSWERS or len(stripped) < 8


# ============================================================
# Fallback evaluation when Gemini is unavailable
# ============================================================

_TRIVIAL_EVALUATION: Dict[str, Any] = {
    "grammar_score": 5,
    "confidence_score": 5,
    "technical_accuracy": 5,
    "relevance_score": 0,
    "completeness_score": 0,
    "overall_score": 3,
    "ai_feedback": (
        "The answer is too short to demonstrate your understanding. "
        "Provide a clear explanation and, where appropriate, a real example."
    ),
    "strengths": [],
    "weaknesses": [
        "Insufficient answer",
        "No explanation provided",
    ],
    "improvement_tips": [
        "Explain your approach in detail.",
        "Provide a relevant real-world example.",
    ],
}


def _fallback_evaluation(reason: str = "") -> Dict[str, Any]:
    """Return a neutral evaluation when Gemini cannot be reached."""
    return {
        "grammar_score": 60,
        "confidence_score": 55,
        "technical_accuracy": 50,
        "relevance_score": 50,
        "completeness_score": 50,
        "overall_score": 55,
        "ai_feedback": (
            "We could not complete the AI evaluation at this time. "
            "Please try again. Your answer has been noted."
            + (f" ({reason})" if reason else "")
        ),
        "strengths": [],
        "weaknesses": [],
        "improvement_tips": [],
    }


class InterviewService:

    # ========================================================
    # Gemini client — reuse same SDK as resume_service.py
    # ========================================================

    @staticmethod
    def _get_gemini_client() -> genai.Client:
        if not settings.GEMINI_API_KEY:
            raise RuntimeError(
                "Gemini API key is not configured."
            )
        return genai.Client(api_key=settings.GEMINI_API_KEY)

    # ========================================================
    # Load question dataset
    # ========================================================

    @staticmethod
    def _load_questions() -> List[Dict[str, Any]]:
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                questions = json.load(f)
        except FileNotFoundError:
            raise RuntimeError(f"Interview dataset not found: {DATA_FILE}")
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Invalid interview_questions.json: {exc}")

        if not isinstance(questions, list) or not questions:
            raise RuntimeError(
                "interview_questions.json must be a non-empty JSON array."
            )
        return questions

    # ========================================================
    # Start Interview
    # ========================================================

    @staticmethod
    def start_mock_interview(
        interview_type: str,
        company: str,
        user_id: str,
    ) -> Dict[str, Any]:

        questions = InterviewService._load_questions()
        company_lower = company.strip().lower()

        # Prefer company-specific questions
        company_questions = [
            q for q in questions
            if company_lower in [
                str(c).strip().lower()
                for c in q.get("companies", [])
            ]
        ]
        pool = company_questions if company_questions else questions

        selected = random.choice(pool)
        session_id = f"int_sess_{uuid.uuid4().hex}"

        INTERVIEW_SESSIONS[session_id] = {
            "user_id": str(user_id),
            "company": company,
            "interview_type": interview_type,
            "question_ids": [str(selected.get("id"))],
            "current_question_id": str(selected.get("id")),
        }

        logger.info(
            f"Interview started | user={user_id} | "
            f"company={company} | question={selected.get('id')}"
        )

        return {
            "session_id": session_id,
            "interview_type": interview_type,
            "target_company": company,
            "first_question": {
                "id": selected.get("id"),
                "question": selected.get("question"),
            },
        }

    # ========================================================
    # Find question by ID
    # ========================================================

    @staticmethod
    def _find_question(question_id: str) -> Dict[str, Any]:
        for q in InterviewService._load_questions():
            if str(q.get("id")) == str(question_id):
                return q
        return {}

    # ========================================================
    # Gemini semantic evaluation
    # ========================================================

    @staticmethod
    def _evaluate_with_gemini(
        question_text: str,
        category: str,
        difficulty: str,
        expected_topics: List[str],
        recommended_structure: str,
        student_answer: str,
    ) -> Dict[str, Any]:
        """
        Send question + answer to Gemini for semantic evaluation.
        Returns a dict with scores and feedback.
        Never raises — returns _fallback_evaluation on any error.
        """

        topics_str = "\n".join(
            f"- {t}" for t in expected_topics
        ) if expected_topics else "General understanding"

        prompt = f"""You are an expert technical and HR interviewer evaluating a college student's placement interview answer.

Evaluate the student's answer based on its MEANING, correctness, relevance, completeness and communication quality.

INTERVIEW DETAILS:
- Question: {question_text}
- Category: {category}
- Difficulty: {difficulty}
- Expected topics: {topics_str}
- Recommended structure: {recommended_structure}

STUDENT'S ANSWER:
"{student_answer}"

IMPORTANT EVALUATION RULES:
1. Evaluate MEANING and UNDERSTANDING, NOT exact keyword matching.
2. Do not penalise the student for using different words than the expected topics, as long as the concept is covered.
3. Do not give a high score just because the answer is long.
4. Do not give a low score just because the answer is short, if it is concise and correct.
5. For behavioral/HR questions: evaluate practical reasoning, communication, teamwork, examples and relevance.
6. For technical questions: evaluate technical correctness, conceptual understanding and explanation quality.
7. STAR method is recommended for behavioral questions but is NOT mandatory — a good structured answer without STAR labels should still receive a high score.
8. If the answer is nonsense, irrelevant, or does not address the question at all, give a low score.
9. Feedback MUST specifically refer to the student's actual answer — avoid generic feedback.
10. Do NOT invent facts about the student's answer.

SCORING WEIGHTS:
For behavioral/HR: relevance(25%) + completeness(20%) + grammar(15%) + confidence(15%) + problem_solving(15%) + structure(10%)
For technical: technical_accuracy(35%) + relevance(25%) + completeness(15%) + clarity(15%) + communication(10%)

Return ONLY valid JSON. No markdown. No explanation outside the JSON.

Required JSON format:
{{
    "grammar_score": 0,
    "confidence_score": 0,
    "technical_accuracy": 0,
    "relevance_score": 0,
    "completeness_score": 0,
    "overall_score": 0,
    "ai_feedback": "specific feedback referencing the student's actual answer",
    "strengths": ["specific strength 1"],
    "weaknesses": ["specific weakness 1"],
    "improvement_tips": ["specific actionable tip 1"]
}}

All scores MUST be integers from 0 to 100.
overall_score should reflect the weighted calculation above.
"""

        try:
            client = InterviewService._get_gemini_client()
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )
            raw = response.text.strip()

            # Strip markdown fences if Gemini adds them
            if raw.startswith("```json"):
                raw = raw[7:]
            elif raw.startswith("```"):
                raw = raw[3:]
            if raw.endswith("```"):
                raw = raw[:-3]
            raw = raw.strip()

            result: Dict[str, Any] = json.loads(raw)

            # Ensure all required fields exist and are valid ints
            int_fields = [
                "grammar_score", "confidence_score", "technical_accuracy",
                "relevance_score", "completeness_score", "overall_score",
            ]
            for field in int_fields:
                val = result.get(field, 0)
                result[field] = max(0, min(100, int(val)))

            result.setdefault("ai_feedback", "No feedback available.")
            result.setdefault("strengths", [])
            result.setdefault("weaknesses", [])
            result.setdefault("improvement_tips", [])

            return result

        except RuntimeError as exc:
            # Missing API key
            logger.error(f"Gemini config error: {exc}")
            return _fallback_evaluation(str(exc))

        except json.JSONDecodeError as exc:
            logger.error(f"Gemini returned invalid JSON: {exc}")
            return _fallback_evaluation("Invalid AI response format")

        except Exception as exc:
            # Never expose details to the caller
            logger.error(f"Gemini evaluation error: {type(exc).__name__}: {exc}")
            return _fallback_evaluation("AI evaluation temporarily unavailable")

    # ========================================================
    # Evaluate Answer — main entry point
    # ========================================================

    @staticmethod
    def evaluate_answer(
        session_id: str,
        user_answer: str,
        user_id: str,
    ) -> Dict[str, Any]:

        answer = (user_answer or "").strip()

        # ── Session validation ───────────────────────────────
        session = INTERVIEW_SESSIONS.get(session_id)

        # A missing session AND a session owned by a different
        # user must return the identical response shape, so a
        # caller can't distinguish "doesn't exist" from
        # "exists but isn't yours" (which would itself leak
        # that a given session_id is valid/in-use).
        if session is None or session.get("user_id") != str(user_id):
            return {
                "evaluation": {
                    "grammar_score": 0,
                    "confidence_score": 0,
                    "technical_accuracy": 0,
                    "overall_score": 0,
                    "ai_feedback": (
                        "Interview session not found. "
                        "Please start a new interview."
                    ),
                    "strengths": [],
                    "weaknesses": ["Invalid or expired session"],
                    "next_question": None,
                }
            }

        # ── Get current question ─────────────────────────────
        current_question_id = session.get("current_question_id", "")
        current_question = InterviewService._find_question(current_question_id)

        question_text = current_question.get("question", "Unknown question")
        category = current_question.get("category", "General")
        difficulty = current_question.get("difficulty", "Medium")
        expected_topics = current_question.get("expected_topics", [])
        recommended_structure = current_question.get("recommended_structure", "None")

        # ── Trivial / empty answer ───────────────────────────
        if _is_trivial_answer(answer):
            eval_result = dict(_TRIVIAL_EVALUATION)
        else:
            # ── Gemini semantic evaluation ───────────────────
            eval_result = InterviewService._evaluate_with_gemini(
                question_text=question_text,
                category=category,
                difficulty=difficulty,
                expected_topics=expected_topics,
                recommended_structure=recommended_structure,
                student_answer=answer,
            )

        # ── Get next question ────────────────────────────────
        next_question = InterviewService._get_next_question(session)

        logger.info(
            f"Interview eval | session={session_id} | "
            f"question={current_question_id} | "
            f"overall={eval_result.get('overall_score', 0)}"
        )

        return {
            "evaluation": {
                "grammar_score": eval_result.get("grammar_score", 0),
                "confidence_score": eval_result.get("confidence_score", 0),
                "technical_accuracy": eval_result.get("technical_accuracy", 0),
                "relevance_score": eval_result.get("relevance_score", 0),
                "completeness_score": eval_result.get("completeness_score", 0),
                "overall_score": eval_result.get("overall_score", 0),
                "ai_feedback": eval_result.get("ai_feedback", ""),
                "strengths": eval_result.get("strengths", []),
                "weaknesses": eval_result.get("weaknesses", []),
                "improvement_tips": eval_result.get("improvement_tips", []),
                "next_question": next_question,
            }
        }

    # ========================================================
    # Select next unused question for the session
    # ========================================================

    @staticmethod
    def _get_next_question(session: Dict[str, Any]) -> Dict[str, Any]:
        questions = InterviewService._load_questions()
        company_lower = str(session.get("company", "")).strip().lower()
        used_ids = {str(q) for q in session.get("question_ids", [])}

        # Prefer company questions
        company_questions = [
            q for q in questions
            if company_lower in [
                str(c).strip().lower()
                for c in q.get("companies", [])
            ]
        ]
        pool = company_questions if company_questions else questions

        unused = [q for q in pool if str(q.get("id")) not in used_ids]

        # Reset if all questions used
        if not unused:
            session["question_ids"] = []
            unused = pool

        selected = random.choice(unused)
        qid = str(selected.get("id"))

        session["question_ids"].append(qid)
        session["current_question_id"] = qid

        return {
            "id": selected.get("id"),
            "question": selected.get("question"),
        }


# ============================================================
# Service instance
# ============================================================

interview_service = InterviewService()
