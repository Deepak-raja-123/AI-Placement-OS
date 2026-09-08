from collections import Counter
import re
from typing import Any

from app.services.job_match_service import calculate_match


KNOWN_SKILLS = (
    "python", "java", "javascript", "typescript", "react", "node.js", "fastapi",
    "sql", "postgresql", "mysql", "mongodb", "aws", "azure", "gcp", "docker",
    "kubernetes", "tensorflow", "pytorch", "machine learning", "deep learning",
    "data analysis", "pandas", "numpy", "spark", "tableau", "git", "excel",
)


def _label(value: Any) -> str:
    return str(value or "").strip()


def _counter(items: list[str]) -> list[dict[str, Any]]:
    return [{"label": label, "count": count} for label, count in Counter(item for item in items if item).most_common()]


def analyze_jobs(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    cities, states, roles, skills, experience, employment, salary_values = [], [], [], [], [], [], []
    remote = 0
    for job in jobs:
        location = _label(job.get("location"))
        parts = [part.strip() for part in location.split(",") if part.strip()]
        if parts:
            cities.append(parts[0])
        if len(parts) > 1:
            states.append(parts[-1])
        title = _label(job.get("title"))
        if title:
            roles.append(title)
        text = " ".join(_label(job.get(key)) for key in ("title", "description", "category")).lower()
        skills.extend(skill.title() for skill in KNOWN_SKILLS if re.search(rf"(?<![\w]){re.escape(skill)}(?![\w])", text))
        for key in ("contract_type", "contract_time"):
            value = _label(job.get(key))
            if value:
                employment.append(value)
        if any(term in text for term in ("remote", "work from home", "wfh")):
            remote += 1
        for key in ("salary_min", "salary_max"):
            value = job.get(key)
            if isinstance(value, (int, float)):
                salary_values.append(value)
        matches = re.findall(r"(?:\d+\+?\s+years?|entry[- ]level|fresher|graduate)", text)
        experience.extend(match.title() for match in matches)
    return {
        "total_jobs": len(jobs),
        "jobs_by_city": _counter(cities),
        "jobs_by_state": _counter(states),
        "jobs_by_role": _counter(roles),
        "jobs_by_skill": _counter(skills),
        "jobs_by_experience": _counter(experience),
        "jobs_by_employment_type": _counter(employment),
        "remote_jobs": remote,
        "onsite_or_unspecified_jobs": len(jobs) - remote,
        "remote_available": bool(jobs),
        "salary": {
            "available": bool(salary_values),
            "min": min(salary_values) if salary_values else None,
            "max": max(salary_values) if salary_values else None,
            "average": round(sum(salary_values) / len(salary_values)) if salary_values else None,
            "currency": next((_label(job.get("currency")) for job in jobs if job.get("currency")), None),
        },
    }


def rank_jobs(profile: Any, resume: Any, jobs: list[dict[str, Any]], limit: int = 10) -> list[dict[str, Any]]:
    ranked = []
    for job in jobs:
        result = calculate_match(profile, resume, job)
        ranked.append({**job, **result})
    return sorted(ranked, key=lambda job: job.get("match_score", 0), reverse=True)[:limit]
