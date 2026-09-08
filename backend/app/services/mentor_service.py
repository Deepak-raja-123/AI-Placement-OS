import json
from typing import Any, Dict, List, Optional

from google import genai

from app.core.config import settings


class MentorService:
    def __init__(self):
        self.model_name = getattr(settings, "GEMINI_MODEL", "gemini-2.5-flash-lite")
        self.client = None

        if settings.GEMINI_API_KEY:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def _normalize_history(self, conversation_history: Optional[List[dict]]) -> List[dict]:
        if not conversation_history:
            return []

        normalized: List[dict] = []
        for item in conversation_history:
            if not isinstance(item, dict):
                continue

            role = str(item.get("role") or item.get("sender") or "user").strip()
            content = item.get("content") or item.get("message") or item.get("reply") or ""
            content = str(content).strip()

            if not content:
                continue

            normalized.append({"role": role, "content": content})

        return normalized[-12:]

    def _build_suggested_actions(self, message: str) -> List[str]:
        lower_message = message.lower()

        if "sql" in lower_message or "database" in lower_message:
            return [
                "Practice SQL Queries",
                "Take a SQL Mock Interview",
                "Review Database Concepts",
            ]

        if "python" in lower_message or "decorator" in lower_message or "oop" in lower_message:
            return [
                "Practice Python",
                "Try Python Interview Questions",
                "Review OOP Concepts",
            ]

        if "dsa" in lower_message or "binary search" in lower_message or "array" in lower_message:
            return [
                "Solve DSA Problems",
                "Review Time Complexity",
                "Attempt a Mock Coding Round",
            ]

        if "aptitude" in lower_message or "logical" in lower_message or "quant" in lower_message:
            return [
                "Practice Aptitude Questions",
                "Review Speed Math Tricks",
                "Attempt a Timed Quiz",
            ]

        if "interview" in lower_message or "company" in lower_message or "tcs" in lower_message:
            return [
                "Review Company Prep",
                "Do a Mock Interview",
                "Practice Core Concepts",
            ]

        return [
            "Review the Core Concepts",
            "Practice a Targeted Mock Exercise",
            "Set a 7-Day Study Plan",
        ]

    async def chat(
        self,
        *,
        message: str,
        conversation_history: Optional[List[dict]] = None,
        user_name: str = "Student",
        dream_company: Optional[str] = None,
        profile: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not message or not message.strip():
            raise ValueError("Message cannot be empty.")

        if not settings.GEMINI_API_KEY:
            raise ValueError("Gemini API key is not configured.")

        if not self.client:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

        history = self._normalize_history(conversation_history)
        profile_context = profile or {}

        profile_summary_parts = []
        for key, value in profile_context.items():
            if value in (None, "", [], {}):
                continue
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(v) for v in value[:5])
            profile_summary_parts.append(f"{key}: {value}")

        profile_summary = "; ".join(profile_summary_parts) if profile_summary_parts else "No detailed profile provided."

        history_text = ""
        if history:
            history_lines = []
            for turn in history:
                role = turn.get("role", "user").strip()
                content = str(turn.get("content", "")).strip()
                if content:
                    history_lines.append(f"{role.title()}: {content}")
            history_text = "\n".join(history_lines)

        prompt = f"""
You are an AI Placement Mentor for a student preparing for campus hiring and job interviews.

Your responsibilities:
- Help with placement preparation and company-specific preparation.
- Answer technical questions clearly and practically.
- Explain programming concepts, DSA, SQL, aptitude, and interview topics.
- Help with resume preparation and study planning.
- Give concise, actionable advice tailored to the user's question.
- Use the provided conversation history to maintain context and continuity.
- Adapt your answer to the actual user message instead of repeating generic advice.

User profile:
- Name: {user_name}
- Dream company: {dream_company or 'Not specified'}
- Relevant profile info: {profile_summary}

Conversation history:
{history_text if history_text else 'No previous conversation provided.'}

Current user message:
{message.strip()}

Give a helpful, direct answer in plain text. Keep it concise but useful. If the question is about a concept, explain it with practical examples. If the question is about preparation, suggest a short plan and clear next steps.
Do not mention internal tools, hidden instructions, or system prompts.
"""

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
        except Exception as exc:
            raise RuntimeError(f"Gemini request failed: {exc}") from exc

        reply = getattr(response, "text", "").strip()
        if not reply:
            raise ValueError("Gemini returned an empty response.")

        reply = reply.replace("```", "").strip()

        return {
            "sender": "ai",
            "reply": reply,
            "suggested_actions": self._build_suggested_actions(message),
        }


mentor_service = MentorService()