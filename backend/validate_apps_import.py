"""Read-only validation of APPS candidates against CodingQuestion."""

import asyncio
import json
from collections import Counter
from pathlib import Path
from typing import Any

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.coding import CodingQuestion


BASE_DIR = Path(__file__).resolve().parent
CANDIDATES_PATH = BASE_DIR / "data" / "apps_coding_candidates.json"
REPORT_PATH = BASE_DIR / "data" / "apps_import_validation_report.json"
DOCUMENTED_DIFFICULTIES = {"Easy", "Medium", "Hard"}
SUPPORTED_EXECUTION_MODES = {"standard", "structured"}


def _load_candidates() -> list[dict[str, Any]]:
    with CANDIDATES_PATH.open(encoding="utf-8") as source:
        data = json.load(source)
    candidates = data.get("candidates")
    if not isinstance(candidates, list):
        raise ValueError("apps_coding_candidates.json must contain a candidates list")
    return candidates


def _mapped_candidate(candidate: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(candidate.get("problem_id", "")),
        "title": candidate.get("title"),
        "description": candidate.get("question"),
        "difficulty": candidate.get("difficulty"),
        "topic": candidate.get("topic"),
        "company_tags": candidate.get("company_tags", []),
        "sample_test_cases": candidate.get("test_cases"),
        "hidden_test_cases": [],
        "hints": candidate.get("hints", []),
        "starter_code": candidate.get("starter_code") or {},
        "execution_mode": "standard",
        "xp_reward": 10,
        "estimated_minutes": 20,
    }


def _validate_candidate(candidate: Any) -> tuple[dict[str, Any] | None, list[str]]:
    if not isinstance(candidate, dict):
        return None, ["candidate is not an object"]

    mapped = _mapped_candidate(candidate)
    reasons: list[str] = []

    if not mapped["id"]:
        reasons.append("missing required field: id")
    elif len(mapped["id"]) > 36:
        reasons.append("id exceeds model length 36")
    if not isinstance(mapped["title"], str) or not mapped["title"].strip():
        reasons.append("missing required field: title")
    elif len(mapped["title"]) > 255:
        reasons.append("title exceeds model length 255")
    if not isinstance(mapped["description"], str) or not mapped["description"].strip():
        reasons.append("missing required field: description")
    if not isinstance(mapped["difficulty"], str) or mapped["difficulty"] not in DOCUMENTED_DIFFICULTIES:
        reasons.append(
            f"difficulty schema conflict: preserved APPS value {mapped['difficulty']!r} is outside Easy/Medium/Hard"
        )
    if not isinstance(mapped["topic"], str) or not mapped["topic"].strip():
        reasons.append("missing required field: topic")
    elif len(mapped["topic"]) > 100:
        reasons.append("topic exceeds model length 100")

    test_cases = mapped["sample_test_cases"]
    if not isinstance(test_cases, list) or not test_cases:
        reasons.append("test cases are missing or empty")
    else:
        for index, test_case in enumerate(test_cases, start=1):
            if (
                not isinstance(test_case, dict)
                or not isinstance(test_case.get("input"), str)
                or not isinstance(test_case.get("expected_output"), str)
            ):
                reasons.append(f"test case {index} is not executor-compatible")

    if mapped["execution_mode"] not in SUPPORTED_EXECUTION_MODES:
        reasons.append(f"execution mode is unsupported: {mapped['execution_mode']!r}")

    starter_code = candidate.get("starter_code")
    if starter_code not in (None, "") and not isinstance(starter_code, dict):
        reasons.append("starter_code is not compatible with model JSON dict shape")
    if not isinstance(mapped["company_tags"], list):
        reasons.append("company_tags is not a JSON list")

    return mapped, reasons


async def _existing_conflicts(candidates: list[dict[str, Any]]) -> dict[str, set[str]]:
    ids = {candidate["id"] for candidate in candidates if candidate.get("id")}
    titles = {candidate["title"] for candidate in candidates if isinstance(candidate.get("title"), str)}
    descriptions = {candidate["description"] for candidate in candidates if isinstance(candidate.get("description"), str)}

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(CodingQuestion.id, CodingQuestion.title, CodingQuestion.description).where(
                (CodingQuestion.id.in_(ids))
                | (CodingQuestion.title.in_(titles))
                | (CodingQuestion.description.in_(descriptions))
            )
        )
        rows = result.all()

    return {
        "ids": {row.id for row in rows if row.id in ids},
        "titles": {row.title for row in rows if row.title in titles},
        "descriptions": {row.description for row in rows if row.description in descriptions},
    }


async def validate() -> dict[str, Any]:
    candidates = _load_candidates()
    mapped_candidates: list[dict[str, Any]] = []
    candidate_reasons: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()
    difficulty_conflicts = 0
    missing_required = 0
    test_case_problems = 0
    execution_mode_problems = 0

    for candidate in candidates:
        mapped, reasons = _validate_candidate(candidate)
        if mapped is not None:
            mapped_candidates.append(mapped)
        if reasons:
            candidate_reasons.append({
                "problem_id": candidate.get("problem_id") if isinstance(candidate, dict) else None,
                "reasons": reasons,
            })
            reason_counts.update(reasons)
            if any("difficulty schema conflict" in reason for reason in reasons):
                difficulty_conflicts += 1
            if any("missing required field" in reason for reason in reasons):
                missing_required += 1
            if any("test case" in reason for reason in reasons):
                test_case_problems += 1
            if any("execution mode" in reason for reason in reasons):
                execution_mode_problems += 1

    conflicts = await _existing_conflicts(mapped_candidates)
    existing_conflict_ids = conflicts["ids"]
    existing_conflict_titles = conflicts["titles"]
    existing_conflict_descriptions = conflicts["descriptions"]
    existing_conflict_candidates = sum(
        1
        for candidate in mapped_candidates
        if candidate["id"] in existing_conflict_ids
        or candidate["title"] in existing_conflict_titles
        or candidate["description"] in existing_conflict_descriptions
    )

    invalid_candidates = len(candidate_reasons)
    valid_candidates = len(candidates) - invalid_candidates
    report = {
        "total_candidates": len(candidates),
        "valid_candidates": valid_candidates,
        "invalid_candidates": invalid_candidates,
        "existing_conflicts": existing_conflict_candidates,
        "difficulty_schema_conflicts": difficulty_conflicts,
        "missing_required_fields": missing_required,
        "test_case_problems": test_case_problems,
        "execution_mode_problems": execution_mode_problems,
        "safe_to_import": max(valid_candidates - existing_conflict_candidates, 0),
        "mapped_model_fields": ["id", "title", "description", "difficulty", "topic", "company_tags", "sample_test_cases", "hidden_test_cases", "hints", "starter_code", "execution_mode", "xp_reward", "estimated_minutes"],
        "execution_mode_selected": "standard",
        "difficulty_policy": "Preserve competition/interview/introductory; no mapping was performed.",
        "rejection_reasons": [
            {"reason": reason, "count": count}
            for reason, count in sorted(reason_counts.items())
        ],
        "conflict_details": {
            "ids": sorted(existing_conflict_ids),
            "titles": sorted(existing_conflict_titles),
            "descriptions": len(existing_conflict_descriptions),
        },
        "candidate_details": candidate_reasons,
        "database_changes": 0,
        "import_performed": False,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> None:
    report = asyncio.run(validate())
    for key in (
        "total_candidates",
        "valid_candidates",
        "invalid_candidates",
        "existing_conflicts",
        "difficulty_schema_conflicts",
        "missing_required_fields",
        "test_case_problems",
        "execution_mode_problems",
        "safe_to_import",
    ):
        print(f"{key.replace('_', ' ').title()}: {report[key]}")
    print("DATABASE CHANGES: 0")
    print("IMPORT NOT PERFORMED")
    print(f"Report written to: {REPORT_PATH}")


if __name__ == "__main__":
    main()