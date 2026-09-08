"""Explainable, deterministic matching for normalized Adzuna jobs."""

import re
from typing import Any

from app.models.profile import StudentProfile
from app.models.resume import ResumeAnalysis

SKILL_PATTERNS = (
    "python", "java", "javascript", "typescript", "react", "node.js", "fastapi",
    "sql", "postgresql", "mysql", "mongodb", "aws", "azure", "gcp", "docker",
    "kubernetes", "tensorflow", "pytorch", "machine learning", "deep learning",
    "data analysis", "pandas", "numpy", "spark", "tableau", "git", "excel",
)


def _text(value: Any) -> str:
    return str(value or "").lower()


def _profile_skills(profile: StudentProfile | None, resume: ResumeAnalysis | None) -> set[str]:
    values: list[str] = []
    if profile:
        for field in (profile.programming_languages, profile.technologies, profile.known_skills):
            values.extend(field or [])
    if resume:
        values.extend(resume.matched_keywords or [])
    return {_text(value).strip() for value in values if _text(value).strip()}


def calculate_match(profile: StudentProfile | None, resume: ResumeAnalysis | None, job: dict) -> dict:
    job_text = _text(" ".join(str(job.get(key) or "") for key in ("title", "description", "category")))
    required = [skill for skill in SKILL_PATTERNS if re.search(rf"(?<![\w]){re.escape(skill)}(?![\w])", job_text)]
    user_skills = _profile_skills(profile, resume)
    matched = [skill.title() for skill in required if any(skill == candidate or skill in candidate or candidate in skill for candidate in user_skills)]
    missing = [skill.title() for skill in required if skill.title() not in matched]
    skill_score = (len(matched) / len(required) * 50) if required else 25
    title = _text(job.get("title"))
    role_score = 10 if any(skill in title for skill in user_skills if len(skill) > 2) else 0
    education_score = 10 if profile and _text(profile.degree) in job_text else 0
    score = round(min(100, skill_score + role_score + education_score + (20 if not required else 0)))
    if score >= 80:
        recommendation = "Strong match based on your profile."
    elif score >= 55:
        recommendation = "Good match. Strengthen the missing skills to improve your fit."
    else:
        recommendation = "Review the skill gaps before applying."
    job_location = _text(job.get("location"))
    profile_location = _text(getattr(profile, "preferred_location", ""))
    role_text = _text(" ".join(str(value or "") for value in (getattr(profile, "department", ""), getattr(profile, "dream_company", ""))))
    role_match = 100 if role_text and any(part in title for part in role_text.split() if len(part) > 3) else (50 if title else 0)
    location_match = 100 if profile_location and profile_location in job_location else (50 if job_location else 0)
    education_match = 100 if profile and _text(profile.degree) and _text(profile.degree) in job_text else (50 if profile else 0)
    experience_match = None
    return {
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommendation": recommendation,
        "why_matches": _why_matches(matched, role_match, location_match, education_match),
        "match_factors": {
            "skills": round(len(matched) / len(required) * 100) if required else 50,
            "role": role_match,
            "experience": experience_match,
            "location": location_match,
            "education": education_match,
        },
    }


def _why_matches(matched: list[str], role_match: int, location_match: int, education_match: int) -> list[str]:
    reasons = []
    if matched:
        reasons.append(f"Matches your skills: {', '.join(matched)}.")
    if role_match >= 75:
        reasons.append("The role aligns with your profile focus.")
    if location_match >= 75:
        reasons.append("The location matches your preference.")
    if education_match >= 75:
        reasons.append("The role references your education.")
    return reasons