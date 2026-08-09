import json
import pymupdf as fitz  # PyMuPDF >= 1.25 — `fitz` name kept for compatibility

from google import genai

from app.core.config import settings


class ResumeService:

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is not configured in .env"
            )

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        self.model_name = getattr(
            settings,
            "GEMINI_MODEL",
            "gemini-2.5-flash-lite",
        )

    def analyze_resume_file(self, pdf_path: str):

        # ====================================================
        # Read PDF
        # ====================================================

        document = fitz.open(pdf_path)

        resume_text = ""

        for page in document:
            resume_text += page.get_text()

        document.close()

        if not resume_text.strip():
            raise ValueError(
                "Could not extract text from the PDF."
            )

        # ====================================================
        # Gemini Prompt
        # ====================================================

        prompt = f"""
You are an ATS Resume Analyzer.

Analyze the following resume carefully.

Return ONLY valid JSON.
Do not use markdown.
Do not use ```json.
Do not include explanations outside the JSON.

Required format:

{{
    "ats_score": 0,
    "keyword_match_percentage": 0,
    "matched_keywords": [],
    "missing_keywords": [],
    "ai_suggestions": []
}}

Rules:

- ats_score must be an integer from 0 to 100.
- keyword_match_percentage must be an integer from 0 to 100.
- matched_keywords must be an array of strings.
- missing_keywords must be an array of strings.
- ai_suggestions must be an array of strings.
- Evaluate the resume based on ATS readability, structure,
  skills, experience, education, keywords and professional quality.

Resume:

{resume_text}
"""

        # ====================================================
        # Gemini Request
        # ====================================================

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )

        response_text = response.text.strip()

        # ====================================================
        # Clean Gemini Response
        # ====================================================

        if response_text.startswith("```json"):
            response_text = response_text[7:]

        elif response_text.startswith("```"):
            response_text = response_text[3:]

        if response_text.endswith("```"):
            response_text = response_text[:-3]

        response_text = response_text.strip()

        # ====================================================
        # Convert to JSON
        # ====================================================

        try:
            result = json.loads(response_text)

        except json.JSONDecodeError as e:
            raise ValueError(
                f"Gemini returned invalid JSON: {e}"
            )

        # ====================================================
        # Validate Result
        # ====================================================

        result.setdefault("ats_score", 0)
        result.setdefault(
            "keyword_match_percentage",
            0,
        )
        result.setdefault(
            "matched_keywords",
            [],
        )
        result.setdefault(
            "missing_keywords",
            [],
        )
        result.setdefault(
            "ai_suggestions",
            [],
        )

        return result


resume_service = ResumeService()