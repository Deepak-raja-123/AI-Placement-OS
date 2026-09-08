import argparse
import asyncio
import json
import re
import uuid
from collections import Counter
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.core.database import AsyncSessionLocal
from app.core.jwt import create_access_token
from app.models.coding import CodingQuestion
from app.models.user import User
from app.main import app

BASE_DIR = Path(__file__).resolve().parent
CANDIDATES_PATH = BASE_DIR / "data" / "apps_coding_candidates.json"
REPORT_PATH = BASE_DIR / "data" / "apps_validated_import_report.json"

DIFFICULTY_MAP = {
    "introductory": "Easy",
    "interview": "Medium",
    "competition": "Hard",
}

TOPIC_PATTERNS = {
    "Arrays": ["array", "subarray", "prefix", "suffix", "two pointers", "merge sort"],
    "Strings": ["string", "substring", "palindrome", "regex", "anagram"],
    "Graphs": ["graph", "tree", "dfs", "bfs", "shortest path", "topological", "cycle"],
    "Dynamic Programming": ["dp", "dynamic programming", "knapsack", "longest", "minimum cost", "coin change"],
    "Greedy": ["greedy", "optimal", "maximize", "minimize", "priority queue"],
    "Math": ["math", "modulo", "number theory", "gcd", "lcm", "prime", "factorial", "binary"],
    "Sorting": ["sort", "ordering", "median", "kth", "merge", "heap"],
    "Binary Search": ["binary search", "search", "monotonic", "lower bound", "upper bound"],
    "Bit Manipulation": ["bitwise", "bit manipulation", "xor", "mask"],
    "Simulation": ["simulation", "implementation", "process", "sequence", "queue", "stack"],
}


def normalize_key(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip().casefold()


def derive_topic(title: Any, description: Any) -> str:
    combined = " ".join([str(title or ""), str(description or "")]).casefold()
    for topic, patterns in TOPIC_PATTERNS.items():
        if any(pattern in combined for pattern in patterns):
            return topic
    return "General"


def safe_starter_code(raw: Any) -> dict[str, str]:
    if raw in (None, ""):
        return {}
    if isinstance(raw, dict):
        cleaned = {str(key): str(value) for key, value in raw.items() if isinstance(value, str) and value.strip()}
        return cleaned
    if isinstance(raw, str):
        cleaned = raw.strip()
        return {"python": cleaned} if cleaned else {}
    return {}


def normalize_company_tags(raw: Any) -> list[str]:
    if not isinstance(raw, list):
        return []
    tags = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            tags.append(item.strip())
    return tags


def normalize_hints(raw: Any) -> list[str]:
    if not isinstance(raw, list):
        return []
    hints = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            hints.append(item.strip())
    return hints


def candidate_to_record(candidate: dict[str, Any], existing_keys: set[str], batch_keys: set[str]) -> tuple[dict[str, Any] | None, str | None]:
    if not isinstance(candidate, dict):
        return None, "candidate is not an object"

    title = (candidate.get("title") or "").strip()
    description = (candidate.get("question") or "").strip()
    difficulty_raw = (candidate.get("difficulty") or "").strip()
    test_cases = candidate.get("test_cases")
    if not title or not description:
        return None, "missing title or question"
    if difficulty_raw not in DIFFICULTY_MAP:
        return None, f"unsupported difficulty: {difficulty_raw!r}"
    if not isinstance(test_cases, list) or not test_cases:
        return None, "missing or empty test_cases"

    normalized_cases: list[dict[str, str]] = []
    for idx, case in enumerate(test_cases, start=1):
        if not isinstance(case, dict):
            return None, f"test_case_{idx}_not_object"
        input_value = case.get("input")
        output_value = case.get("expected_output")
        if not isinstance(input_value, str) or not isinstance(output_value, str):
            return None, f"test_case_{idx}_missing_string_input_output"
        normalized_cases.append({"input": input_value, "expected_output": output_value})

    topic = (candidate.get("topic") or "").strip() or derive_topic(title, description)
    if len(topic) > 100:
        topic = topic[:97] + "..."

    record = {
        "id": str(uuid.uuid4()),
        "title": title[:255],
        "description": description,
        "difficulty": DIFFICULTY_MAP[difficulty_raw],
        "execution_mode": "standard",
        "topic": topic,
        "company_tags": normalize_company_tags(candidate.get("company_tags")),
        "sample_test_cases": normalized_cases,
        "hidden_test_cases": [],
        "hints": normalize_hints(candidate.get("hints")),
        "starter_code": safe_starter_code(candidate.get("starter_code")),
        "xp_reward": 10,
        "estimated_minutes": 20,
    }

    title_key = normalize_key(record["title"])
    description_key = normalize_key(record["description"])
    keys = {title_key, description_key}
    if keys & existing_keys or keys & batch_keys:
        return None, "duplicate title or description"

    batch_keys.update(keys)
    return record, None


async def get_existing_question_keys() -> set[str]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(CodingQuestion.title, CodingQuestion.description))
        rows = result.all()
    keys: set[str] = set()
    for title, description in rows:
        if title:
            keys.add(normalize_key(title))
        if description:
            keys.add(normalize_key(description))
    return keys


async def dry_run() -> dict[str, Any]:
    with CANDIDATES_PATH.open("r", encoding="utf-8") as source:
        payload = json.load(source)
    candidates = payload.get("candidates")
    if not isinstance(candidates, list):
        raise ValueError("apps_coding_candidates.json must contain a candidates list")

    existing_keys = await get_existing_question_keys()
    batch_keys: set[str] = set()
    valid_candidates: list[dict[str, Any]] = []
    duplicate_candidates: list[str] = []
    invalid_candidates: list[dict[str, Any]] = []

    for index, candidate in enumerate(candidates, start=1):
        record, reason = candidate_to_record(candidate, existing_keys, batch_keys)
        if record is None:
            invalid_candidates.append({"index": index, "problem_id": candidate.get("problem_id") if isinstance(candidate, dict) else None, "reason": reason})
            if reason == "duplicate title or description":
                duplicate_candidates.append(str(candidate.get("problem_id") if isinstance(candidate, dict) else index))
            continue
        valid_candidates.append(record)

    records_to_import = valid_candidates
    final_expected_count = len(existing_keys) + len(records_to_import)
    report = {
        "existing_questions": len(await get_existing_question_keys()),
        "candidates": len(candidates),
        "valid_candidates": len(valid_candidates),
        "duplicates": len(duplicate_candidates),
        "records_to_import": len(records_to_import),
        "final_expected_count": final_expected_count,
        "invalid_reasons": invalid_candidates,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Existing questions:", report["existing_questions"])
    print("Candidates:", report["candidates"])
    print("Valid candidates:", report["valid_candidates"])
    print("Duplicates:", report["duplicates"])
    print("Records to import:", report["records_to_import"])
    print("Final expected count:", report["final_expected_count"])
    return report


async def _final_counts() -> tuple[int, dict[str, int], int, int]:
    async with AsyncSessionLocal() as session:
        total_count = await session.scalar(text("SELECT COUNT(*) FROM coding_questions"))
        difficulty_rows = await session.execute(text("SELECT difficulty, COUNT(*) FROM coding_questions GROUP BY difficulty ORDER BY difficulty"))
        difficulty_distribution = {row[0]: row[1] for row in difficulty_rows.fetchall()}
        questions_with_test_cases = await session.scalar(text("SELECT COUNT(*) FROM coding_questions WHERE jsonb_array_length(COALESCE(sample_test_cases::jsonb, '[]'::jsonb)) > 0"))
        duplicate_rows = await session.scalar(text("SELECT COUNT(*) FROM (SELECT title, description, COUNT(*) FROM coding_questions GROUP BY title, description HAVING COUNT(*) > 1) AS dupes"))
    return int(total_count), difficulty_distribution, int(questions_with_test_cases), int(duplicate_rows)


async def apply_import() -> dict[str, Any]:
    report = await dry_run()
    if report["records_to_import"] == 0:
        print("No eligible records to import; aborting import.")
        return {"imported_count": 0, "final_count": report["existing_questions"], "duplicates": report["duplicates"]}

    with CANDIDATES_PATH.open("r", encoding="utf-8") as source:
        payload = json.load(source)
    candidates = payload.get("candidates")
    existing_keys = await get_existing_question_keys()
    batch_keys: set[str] = set()
    imported_records: list[CodingQuestion] = []
    for candidate in candidates:
        record, reason = candidate_to_record(candidate, existing_keys, batch_keys)
        if record is None:
            continue
        imported_records.append(CodingQuestion(**record))

    async with AsyncSessionLocal() as session:
        session.add_all(imported_records)
        await session.commit()

    final_total, difficulty_distribution, questions_with_cases, duplicate_count = await _final_counts()
    result = {
        "existing_questions": report["existing_questions"],
        "imported_count": len(imported_records),
        "final_coding_questions_count": final_total,
        "duplicate_count": report["duplicates"],
        "difficulty_distribution": difficulty_distribution,
        "questions_with_test_cases": questions_with_cases,
        "database_query_count": final_total,
    }
    print("Final coding_questions count:", final_total)
    print("Imported count:", len(imported_records))
    print("Duplicate count:", report["duplicates"])
    print("Difficulty distribution:", difficulty_distribution)
    print("Questions with test cases:", questions_with_cases)
    return result


async def verify_api_retrieval() -> None:
    async with AsyncSessionLocal() as session:
        user = User(
            email=f"apps-import-check-{uuid.uuid4()}@example.com",
            hashed_password="placeholder",
            full_name="API Import Check",
            role="student",
            is_active=True,
            is_verified=True,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

    token = create_access_token(str(user.id))
    client = TestClient(app)
    response = client.get("/api/v1/coding/problems", headers={"Authorization": f"Bearer {token}"})
    print("API status:", response.status_code)
    print("API returned count:", len(response.json()))
    if response.status_code != 200:
        raise RuntimeError(f"API retrieval failed: {response.text}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dry-run and import validated APPS coding candidates without overwriting existing data.")
    parser.add_argument("--apply", action="store_true", help="Run the validated import into PostgreSQL")
    args = parser.parse_args()

    if args.apply:
        asyncio.run(apply_import())
        asyncio.run(verify_api_retrieval())
        return

    asyncio.run(dry_run())


if __name__ == "__main__":
    main()
