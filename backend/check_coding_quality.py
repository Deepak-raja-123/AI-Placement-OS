import asyncio
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.coding import CodingQuestion

SUSPICIOUS_ENDINGS = (
    "give ans",
    "looks like this",
    "the graph c",
    "applying it looks like this",
)

VALID_DIFFICULTIES = {"easy", "medium", "hard"}


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return str(value).strip()


def is_blank(value: Any) -> bool:
    return normalize_text(value) == ""


def description_requires_io(text: str) -> bool:
    lowered = text.lower()
    if "input" in lowered or "output" in lowered:
        return True
    if re.search(r"\b(?:given|you are given|for each|for every|print|compute|determine|find|calculate|output)\b", lowered):
        return True
    return False


def is_genuinely_truncated(text: str) -> bool:
    if len(text) < 120:
        return False
    lowered = text.lower()
    if lowered.endswith("..."):
        return True
    if "..." in lowered and not re.search(r"\b(example|input|output|note|explanation|solution|proof)\b", lowered[-180:]):
        return True
    if re.search(r"\b(?:you|we|it|this|that|then|and)\s+\.\.\.\s*$", lowered):
        return True
    if re.search(r"\b(?:i|he|she|they|we|you|it)\s+[-–—]$", text.strip()):
        return True
    return False


def contains_suspicious_ending(text: str) -> bool:
    lowered = text.lower()
    for marker in SUSPICIOUS_ENDINGS:
        if marker in lowered:
            return True
    if re.search(r"\b(?:give|write|find|solve)\s+(?:ans|answer)\b", lowered):
        return True
    if len(text) > 20 and not re.search(r"[.!?]$", text.strip()) and not text.strip().endswith(")") and not text.strip().endswith("]") and not text.strip().endswith("}"):
        return True
    return False


def has_usable_test_cases(test_cases: Any) -> bool:
    if not isinstance(test_cases, list) or not test_cases:
        return False
    for case in test_cases:
        if not isinstance(case, dict):
            continue
        if not is_blank(case.get("input")) and not is_blank(case.get("expected_output")):
            return True
    return False


def analyze_test_cases(test_cases: Any) -> list[str]:
    reasons: list[str] = []
    if not isinstance(test_cases, list) or not test_cases:
        return ["no usable test cases"]

    for index, case in enumerate(test_cases, start=1):
        if not isinstance(case, dict):
            reasons.append(f"test case {index} is not a dictionary")
            continue
        if is_blank(case.get("input")):
            reasons.append(f"test case {index} missing input")
        if is_blank(case.get("expected_output")):
            reasons.append(f"test case {index} missing expected_output")

    if not any(not is_blank(case.get("input")) and not is_blank(case.get("expected_output")) for case in test_cases if isinstance(case, dict)):
        reasons.append("no usable test cases")

    deduped: list[str] = []
    seen: set[str] = set()
    for reason in reasons:
        if reason not in seen:
            deduped.append(reason)
            seen.add(reason)
    return deduped


def classify_question(question: CodingQuestion, duplicate_titles: set[str]) -> tuple[list[str], list[str]]:
    invalid_reasons: list[str] = []
    warning_reasons: list[str] = []

    title = normalize_text(question.title)
    description = normalize_text(question.description)
    lowered_description = description.lower()

    if len(title) < 4:
        invalid_reasons.append("title is empty or too short")

    if len(description) < 30:
        invalid_reasons.append("description is empty or too short")

    if description_requires_io(description):
        if "input" not in lowered_description:
            invalid_reasons.append("missing Input section")
        if "output" not in lowered_description:
            invalid_reasons.append("missing Output section")

    if is_genuinely_truncated(description):
        invalid_reasons.append("description is genuinely truncated")

    sample_cases = question.sample_test_cases or []
    if isinstance(sample_cases, str):
        sample_cases = []
    invalid_reasons.extend(analyze_test_cases(sample_cases))

    difficulty = normalize_text(question.difficulty)
    if not difficulty or difficulty.lower() not in VALID_DIFFICULTIES:
        invalid_reasons.append("invalid difficulty")

    if is_blank(question.topic):
        warning_reasons.append("missing topic")

    starter_code = question.starter_code or {}
    if not isinstance(starter_code, dict) or not starter_code:
        warning_reasons.append("missing starter code")
    elif all(not normalize_text(v) for v in starter_code.values()):
        warning_reasons.append("missing starter code")

    if title.lower() in duplicate_titles:
        warning_reasons.append("duplicate title")

    if contains_suspicious_ending(description):
        warning_reasons.append("suspicious ending")

    invalid_reasons = list(dict.fromkeys(invalid_reasons))
    warning_reasons = list(dict.fromkeys(warning_reasons))
    return invalid_reasons, warning_reasons


async def collect_questions() -> list[CodingQuestion]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(CodingQuestion).order_by(CodingQuestion.id))
        return list(result.scalars().all())


def build_report(questions: list[CodingQuestion]) -> dict[str, Any]:
    title_map: dict[str, list[str]] = defaultdict(list)
    for question in questions:
        title_key = normalize_text(question.title).lower()
        if title_key:
            title_map[title_key].append(question.id)

    duplicate_titles = {title for title, ids in title_map.items() if len(ids) > 1}

    invalid_entries: list[dict[str, Any]] = []
    warning_entries: list[dict[str, Any]] = []
    valid_entries: list[dict[str, Any]] = []

    invalid_reason_counts: Counter[str] = Counter()
    warning_reason_counts: Counter[str] = Counter()

    for question in questions:
        invalid_reasons, warning_reasons = classify_question(question, duplicate_titles)

        entry = {
            "question_id": question.id,
            "title": normalize_text(question.title) or "",
            "difficulty": normalize_text(question.difficulty) or "",
            "invalid_reasons": invalid_reasons,
            "warning_reasons": warning_reasons,
        }

        if invalid_reasons:
            invalid_entries.append(entry)
            for reason in invalid_reasons:
                invalid_reason_counts[reason] += 1
        elif warning_reasons:
            warning_entries.append(entry)
            for reason in warning_reasons:
                warning_reason_counts[reason] += 1
        else:
            valid_entries.append(entry)

    total_questions = len(questions)
    valid_questions = len(valid_entries)
    invalid_questions = len(invalid_entries)
    warning_questions = len(warning_entries)

    report = {
        "total_questions": total_questions,
        "valid_questions": valid_questions,
        "invalid_questions": invalid_questions,
        "warning_questions": warning_questions,
        "invalid_reasons_with_counts": dict(sorted(invalid_reason_counts.items())),
        "warning_reasons_with_counts": dict(sorted(warning_reason_counts.items())),
        "invalid_questions_list": [
            {"question_id": q["question_id"], "title": q["title"]}
            for q in invalid_entries
        ],
        "warning_questions_list": [
            {"question_id": q["question_id"], "title": q["title"]}
            for q in warning_entries
        ],
        "invalid_entries": invalid_entries,
        "warning_entries": warning_entries,
        "valid_entries": valid_entries,
        "database_changes": 0,
    }
    return report


async def main() -> None:
    questions = await collect_questions()
    report = build_report(questions)

    output_path = Path(__file__).resolve().parent / "data" / "coding_quality_report_v2.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps({
        "total_questions": report["total_questions"],
        "valid_questions": report["valid_questions"],
        "invalid_questions": report["invalid_questions"],
        "warning_questions": report["warning_questions"],
        "invalid_reasons_with_counts": report["invalid_reasons_with_counts"],
        "warning_reasons_with_counts": report["warning_reasons_with_counts"],
        "database_changes": report["database_changes"],
    }, indent=2, ensure_ascii=False))
    print("DATABASE CHANGES: 0")


if __name__ == "__main__":
    asyncio.run(main())
