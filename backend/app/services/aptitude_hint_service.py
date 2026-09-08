"""Service that generates a non-revealing AI hint for an aptitude question.

Uses the same Gemini client pattern as mentor_service.py.
The correct answer is NEVER sent back to the caller.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any

from google import genai

from app.core.config import settings

logger = logging.getLogger(__name__)

# Maximum characters we accept for a question string to prevent prompt injection.
_MAX_QUESTION_LENGTH = 800
_MAX_OPTION_LENGTH = 200

_SYSTEM_PROMPT = """\
You are an expert aptitude trainer for students preparing for placement examinations.
Your task is to provide hints, NOT answers.

Rules:
1. Never directly reveal the correct option (A, B, C, or D).
2. Never say "the answer is" or "the correct answer is".
3. Give a logical clue that helps the student solve the problem themselves.
4. For quantitative aptitude: identify the relevant formula or concept, \
explain the first step, and provide useful intermediate guidance without \
completing the entire calculation.
5. For logical reasoning: identify the pattern or relationship to examine \
and guide the student's next reasoning step.
6. For verbal ability: point toward grammar, vocabulary, sentence structure, \
or an elimination strategy.
7. Match the difficulty of the question.
8. Keep the hint concise (2–4 sentences).
9. Do not unnecessarily repeat the entire question.
10. If the student has selected an incorrect option, explain what concept \
they should reconsider without revealing the correct option.

You MUST reply with ONLY valid JSON in this exact format — no markdown, no code \
fences, no extra text:
{
  "hint": "Your helpful hint here",
  "concept": "Short concept name (e.g. Percentage, Ratio, Series)",
  "next_step": "One concrete action the student can take next",
  "difficulty": "Easy|Medium|Hard"
}
"""


class AptitudeHintService:
    """Generates a hint for a single aptitude question via Gemini."""

    def __init__(self) -> None:
        self._client: genai.Client | None = None
        self._model_name: str = getattr(settings, "GEMINI_MODEL", "gemini-2.5-flash-lite")

    def _get_client(self) -> genai.Client:
        if self._client is None:
            if not settings.GEMINI_API_KEY:
                raise ValueError("Gemini API key is not configured.")
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY)
        return self._client

    @staticmethod
    def _truncate(text: str, max_len: int) -> str:
        if len(text) > max_len:
            return text[:max_len] + "…"
        return text

    @staticmethod
    def _extract_json(raw: str) -> dict[str, Any]:
        """Best-effort JSON extraction from a Gemini response string.

        Handles cases where the model wraps its output in markdown code fences
        or prepends/appends extra text.
        """
        # Strip markdown fences if present
        cleaned = re.sub(r"```(?:json)?", "", raw).strip()
        # Try direct parse first
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass
        # Try to find the first {...} block
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {}

    async def generate_hint(
        self,
        *,
        question: str,
        options: list[str],
        category: str = "Aptitude",
        difficulty: str | None = None,
        selected_answer: str | None = None,
    ) -> dict[str, Any]:
        """Call Gemini and return a structured hint dict.

        Returns:
            {
                "hint": str,
                "concept": str,
                "next_step": str,
                "difficulty": str,
            }

        Raises:
            ValueError: when the API key is missing or input is invalid.
            RuntimeError: when Gemini call fails or returns garbage.
        """
        # ── Input validation ──────────────────────────────────────────────
        question = str(question).strip()
        if not question:
            raise ValueError("Question text is required.")
        question = self._truncate(question, _MAX_QUESTION_LENGTH)

        if not isinstance(options, list) or len(options) < 2:
            raise ValueError("At least two answer options are required.")
        safe_options = [
            self._truncate(str(o).strip(), _MAX_OPTION_LENGTH) for o in options[:4]
        ]
        option_lines = "\n".join(
            f"  {chr(65 + i)}. {opt}" for i, opt in enumerate(safe_options)
        )

        category = str(category).strip() or "Aptitude"
        difficulty_line = f"Difficulty: {difficulty}" if difficulty else ""

        selected_line = ""
        if selected_answer:
            selected_line = (
                f"\nThe student has currently selected: {self._truncate(str(selected_answer).strip(), _MAX_OPTION_LENGTH)}"
            )

        # ── Build user-facing prompt ──────────────────────────────────────
        user_prompt = f"""\
Category: {category}
{difficulty_line}

Question:
{question}

Answer options:
{option_lines}
{selected_line}

Provide a hint following the rules above. Reply with JSON only."""

        # ── Call Gemini ───────────────────────────────────────────────────
        client = self._get_client()
        full_prompt = f"{_SYSTEM_PROMPT}\n\n{user_prompt}"

        try:
            response = client.models.generate_content(
                model=self._model_name,
                contents=full_prompt,
            )
        except Exception as exc:
            logger.error("Gemini API error in aptitude hint: %s", exc)
            raise RuntimeError(f"Gemini request failed: {exc}") from exc

        raw_text: str = getattr(response, "text", "") or ""
        if not raw_text.strip():
            raise RuntimeError("Gemini returned an empty response.")

        # ── Parse and validate response ───────────────────────────────────
        parsed = self._extract_json(raw_text)
        hint = str(parsed.get("hint") or "").strip()
        concept = str(parsed.get("concept") or category).strip()
        next_step = str(parsed.get("next_step") or "").strip()
        diff_out = str(parsed.get("difficulty") or difficulty or "Medium").strip()

        if not hint:
            # Fallback: use the raw text as the hint (still better than nothing)
            hint = raw_text.strip()[:500]
            logger.warning("Aptitude hint: JSON parse failed, using raw text as hint.")

        # Security assertion — never include answer indicators
        answer_patterns = [
            "the answer is",
            "correct answer is",
            "correct option is",
        ]
        hint_lower = hint.lower()
        next_lower = next_step.lower()
        for pattern in answer_patterns:
            if pattern in hint_lower or pattern in next_lower:
                hint = (
                    "Focus on understanding the underlying concept for this question type. "
                    "Break the problem into smaller steps."
                )
                next_step = "Re-read the question carefully and identify the key values given."
                logger.warning("Aptitude hint: answer leak detected, replaced with safe fallback.")
                break

        return {
            "hint": hint,
            "concept": concept,
            "next_step": next_step,
            "difficulty": diff_out,
        }


aptitude_hint_service = AptitudeHintService()
