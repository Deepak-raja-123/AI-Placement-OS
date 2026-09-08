"""Prepare read-only APPS coding candidates for later review/import."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
csv.field_size_limit(sys.maxsize)

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "train.csv"
CANDIDATES_PATH = BASE_DIR / "data" / "apps_coding_candidates.json"
REPORT_PATH = BASE_DIR / "data" / "apps_coding_candidates_report.json"


def derived_title(question: str) -> str:
    """Match the first meaningful-line title logic used by import_apps_coding.py."""
    for line in (question or "").splitlines():
        title = line.strip()
        if title:
            return title[:200]
    return ""


def normalize_text(value: str) -> str:
    return " ".join((value or "").split()).casefold()


def parse_string_test_cases(raw_value: str) -> tuple[list[dict[str, str]] | None, str | None]:
    value = (raw_value or "").strip()
    if not value:
        return None, "missing_io"

    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return None, "invalid_io"

    if not isinstance(parsed, dict):
        return None, "structured_io"

    inputs = parsed.get("inputs")
    outputs = parsed.get("outputs")
    if not isinstance(inputs, list) or not isinstance(outputs, list):
        return None, "invalid_io"
    if not inputs or len(inputs) != len(outputs):
        return None, "invalid_io"
    if not all(isinstance(item, str) for item in inputs + outputs):
        return None, "structured_io"

    return [
        {"input": input_value, "expected_output": output_value}
        for input_value, output_value in zip(inputs, outputs)
    ], None


def is_string_io_shape(raw_value: str) -> bool:
    value = (raw_value or "").strip()
    if not value:
        return False
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return False
    return (
        isinstance(parsed, dict)
        and isinstance(parsed.get("inputs"), list)
        and isinstance(parsed.get("outputs"), list)
        and all(isinstance(item, str) for item in parsed["inputs"] + parsed["outputs"])
    )


def generate() -> tuple[dict[str, Any], dict[str, Any]]:
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))

    seen_problem_ids: set[str] = set()
    seen_questions: set[str] = set()
    seen_titles: set[str] = set()
    all_problem_ids: Counter[str] = Counter()
    all_questions: Counter[str] = Counter()
    all_titles: Counter[str] = Counter()
    candidates: list[dict[str, Any]] = []
    difficulty_counts: Counter[str] = Counter()
    duplicate_problem_ids = 0
    duplicate_questions = 0
    duplicate_titles = 0
    rejected_structured = 0
    rejected_missing_io = 0
    rejected_invalid_io = 0
    rejected_missing_question = 0
    rejected_missing_problem_id = 0

    for row in rows:
        problem_id = (row.get("problem_id") or "").strip()
        question = (row.get("question") or "").strip()
        if problem_id:
            all_problem_ids[problem_id] += 1
        if question:
            all_questions[normalize_text(question)] += 1
            all_titles[normalize_text(derived_title(question))] += 1

    duplicate_problem_id_occurrences = sum(count - 1 for count in all_problem_ids.values() if count > 1)
    duplicate_question_occurrences = sum(count - 1 for count in all_questions.values() if count > 1)
    duplicate_title_occurrences = sum(count - 1 for count in all_titles.values() if count > 1)

    for row in rows:
        problem_id = (row.get("problem_id") or "").strip()
        question = (row.get("question") or "").strip()
        difficulty = row.get("difficulty") or ""
        title = derived_title(question)

        if not problem_id:
            rejected_missing_problem_id += 1
            continue
        if not question:
            rejected_missing_question += 1
            continue

        test_cases, rejection = parse_string_test_cases(row.get("input_output") or "")
        if rejection == "missing_io":
            rejected_missing_io += 1
            continue
        if rejection == "structured_io":
            rejected_structured += 1
            continue
        if rejection:
            rejected_invalid_io += 1
            continue

        if problem_id in seen_problem_ids:
            duplicate_problem_ids += 1
            continue
        if normalize_text(question) in seen_questions:
            duplicate_questions += 1
            continue
        if normalize_text(title) in seen_titles:
            duplicate_titles += 1
            continue

        seen_problem_ids.add(problem_id)
        seen_questions.add(normalize_text(question))
        seen_titles.add(normalize_text(title))
        difficulty_counts[difficulty] += 1
        candidates.append({
            "problem_id": problem_id,
            "title": title,
            "question": question,
            "difficulty": difficulty,
            "url": (row.get("url") or "").strip(),
            "starter_code": (row.get("starter_code") or "").strip(),
            "test_cases": test_cases,
        })

    report = {
        "total_dataset_problems": len(rows),
        "string_io_problems": sum(1 for row in rows if is_string_io_shape(row.get("input_output") or "")),
        "rejected_structured_io_problems": rejected_structured,
        "rejected_missing_io_problems": rejected_missing_io,
        "rejected_invalid_io_problems": rejected_invalid_io,
        "rejected_missing_question_problems": rejected_missing_question,
        "rejected_missing_problem_id_problems": rejected_missing_problem_id,
        "duplicate_problem_ids": duplicate_problem_id_occurrences,
        "duplicate_questions": duplicate_question_occurrences,
        "duplicate_derived_titles": duplicate_title_occurrences,
        "duplicate_problem_ids_rejected": duplicate_problem_ids,
        "duplicate_questions_rejected": duplicate_questions,
        "duplicate_derived_titles_rejected": duplicate_titles,
        "final_candidate_problems": len(candidates),
        "total_candidate_test_cases": sum(len(candidate["test_cases"]) for candidate in candidates),
        "difficulty_counts": {
            "competition": difficulty_counts["competition"],
            "interview": difficulty_counts["interview"],
            "introductory": difficulty_counts["introductory"],
        },
        "database_changes": 0,
        "solutions_imported": False,
    }
    return {"candidates": candidates}, report


def main() -> None:
    output, report = generate()
    CANDIDATES_PATH.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Total dataset problems: {report['total_dataset_problems']}")
    print(f"String-I/O problems: {report['string_io_problems']}")
    print(f"Rejected structured-I/O problems: {report['rejected_structured_io_problems']}")
    print(f"Rejected missing-I/O problems: {report['rejected_missing_io_problems']}")
    print(f"Duplicate problem IDs: {report['duplicate_problem_ids']}")
    print(f"Duplicate questions: {report['duplicate_questions']}")
    print(f"Duplicate derived titles: {report['duplicate_derived_titles']}")
    print(f"Final candidate problems: {report['final_candidate_problems']}")
    print(f"Total candidate test cases: {report['total_candidate_test_cases']}")
    print("Difficulty counts:")
    for difficulty, count in report["difficulty_counts"].items():
        print(f"  {difficulty}: {count}")
    print("\nFirst 10 candidates:")
    for candidate in output["candidates"][:10]:
        first_case = candidate["test_cases"][0]
        print(f"  {candidate['problem_id']} | {candidate['title']} | {candidate['difficulty']} | {len(candidate['test_cases'])} test cases")
        print(f"    first input: {first_case['input'][:200]!r}")
        print(f"    first expected output: {first_case['expected_output'][:200]!r}")
    print("\nDatabase changes: 0")
    print(f"Candidates written to: {CANDIDATES_PATH}")
    print(f"Report written to: {REPORT_PATH}")


if __name__ == "__main__":
    main()