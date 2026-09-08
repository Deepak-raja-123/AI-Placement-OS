"""Validate and optionally import the prepared Kaggle coding dataset.

Usage:
    python import_kaggle_coding.py
    python import_kaggle_coding.py --apply
"""

import argparse
import asyncio
import json
import re
import uuid
from pathlib import Path
from typing import Any

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.coding import CodingQuestion


DATA_DIR = Path(__file__).parent / "data"
CONVERTED_PATH = DATA_DIR / "coding_kaggle_converted.json"
STAGING_PATH = DATA_DIR / "coding_kaggle_staging.json"
QUARANTINE_PATH = DATA_DIR / "coding_kaggle_quarantine.json"

DIFFICULTY_MAP = {
    "easy": "Easy",
    "medium": "Medium",
    "hard": "Hard",
}


def _duplicate_key(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).casefold()


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]


def _compatible_test_cases(problem: dict[str, Any]) -> tuple[list[dict[str, str]], list[str]]:
    converted_cases: list[dict[str, str]] = []
    reasons: list[str] = []

    for case in problem.get("converted_test_cases", []):
        if not isinstance(case, dict) or case.get("conversion_status") != "converted":
            reasons.extend(case.get("reasons", []) if isinstance(case, dict) else ["invalid converted test case"])
            continue

        converted = case.get("converted")
        if not isinstance(converted, dict):
            reasons.append("converted test case is not an object")
            continue

        input_value = converted.get("input")
        output_value = converted.get("expected_output")
        if not isinstance(input_value, str) or not isinstance(output_value, str):
            reasons.append("converted test case must contain string input and expected_output")
            continue

        converted_cases.append({"input": input_value, "expected_output": output_value})

    if not converted_cases:
        reasons.append("no deterministic string test cases available")

    return converted_cases, sorted(set(reasons))


def _convert_problem(problem: Any) -> tuple[dict[str, Any] | None, str | None]:
    if not isinstance(problem, dict):
        return None, "problem is not an object"

    title = problem.get("title")
    description = problem.get("description")
    difficulty = problem.get("difficulty")
    topic = problem.get("topic") or "General"

    if not isinstance(title, str) or not title.strip() or len(title.strip()) > 255:
        return None, "title is missing or exceeds 255 characters"
    if not isinstance(description, str) or not description.strip():
        return None, "description is missing"
    if not isinstance(difficulty, str) or difficulty.casefold() not in DIFFICULTY_MAP:
        return None, "difficulty is not Easy, Medium, or Hard"
    if not isinstance(topic, str) or not topic.strip() or len(topic.strip()) > 100:
        return None, "topic is missing or exceeds 100 characters"

    test_cases, reasons = _compatible_test_cases(problem)
    if reasons:
        return None, "; ".join(reasons)

    starter_code = problem.get("starter_code")
    if not isinstance(starter_code, dict):
        starter_code = {}

    return {
        "id": str(uuid.uuid4()),
        "title": title.strip(),
        "description": description.strip(),
        "difficulty": DIFFICULTY_MAP[difficulty.casefold()],
        "execution_mode": "standard",
        "topic": topic.strip(),
        "company_tags": _string_list(problem.get("company_tags")),
        "sample_test_cases": test_cases,
        "hidden_test_cases": [],
        "hints": _string_list(problem.get("hints")),
        "starter_code": starter_code,
        "xp_reward": 10,
        "estimated_minutes": 20,
    }, None


def _load_problems() -> list[dict[str, Any]]:
    with CONVERTED_PATH.open(encoding="utf-8") as source:
        data = json.load(source)
    problems = data.get("problems")
    if not isinstance(problems, list):
        raise ValueError("coding_kaggle_converted.json must contain a problems list")
    return problems


async def _existing_questions() -> list[tuple[str, str]]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(CodingQuestion.title, CodingQuestion.description))
        return list(result.all())


def _write_quarantine(records: list[dict[str, Any]]) -> None:
    with QUARANTINE_PATH.open("w", encoding="utf-8") as target:
        json.dump(
            {
                "source_file": str(CONVERTED_PATH.name),
                "records": records,
            },
            target,
            indent=2,
        )


async def run_import(apply_changes: bool) -> dict[str, int]:
    problems = _load_problems()
    existing = await _existing_questions()
    existing_keys = {_duplicate_key(value) for pair in existing for value in pair}
    batch_keys: set[str] = set()
    candidates: list[dict[str, Any]] = []
    quarantine: list[dict[str, Any]] = []
    skipped_duplicates = 0
    skipped_invalid = 0
    skipped_incompatible = 0

    for problem in problems:
        converted, reason = _convert_problem(problem)
        if reason:
            if "test case" in reason or "test cases" in reason or "serialization" in reason:
                skipped_incompatible += 1
            else:
                skipped_invalid += 1
            quarantine.append({"staging_id": problem.get("staging_id") if isinstance(problem, dict) else None, "reason": reason})
            continue

        keys = {_duplicate_key(converted["title"]), _duplicate_key(converted["description"])}
        if keys & (existing_keys | batch_keys):
            skipped_duplicates += 1
            quarantine.append({"staging_id": problem.get("staging_id"), "reason": "duplicate title or description"})
            continue

        batch_keys.update(keys)
        candidates.append(converted)

    _write_quarantine(quarantine)

    if apply_changes and candidates:
        async with AsyncSessionLocal() as session:
            session.add_all(CodingQuestion(**candidate) for candidate in candidates)
            await session.commit()

    total = len(existing) + (len(candidates) if apply_changes else 0)
    print(f"Existing questions: {len(existing)}")
    print(f"Kaggle questions examined: {len(problems)}")
    print(f"Imported: {len(candidates) if apply_changes else 0}")
    print(f"Skipped duplicates: {skipped_duplicates}")
    print(f"Skipped invalid questions: {skipped_invalid}")
    print(f"Skipped incompatible test cases: {skipped_incompatible}")
    print(f"Total coding questions after import: {total}")
    print(f"Quarantine records: {len(quarantine)} ({QUARANTINE_PATH.name})")
    if not apply_changes:
        print("DRY RUN: no database rows were inserted. Use --apply only after approval.")

    return {
        "existing": len(existing),
        "examined": len(problems),
        "imported": len(candidates) if apply_changes else 0,
        "duplicates": skipped_duplicates,
        "invalid": skipped_invalid,
        "incompatible": skipped_incompatible,
        "total": total,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Insert validated candidates into PostgreSQL")
    args = parser.parse_args()
    asyncio.run(run_import(args.apply))


if __name__ == "__main__":
    main()