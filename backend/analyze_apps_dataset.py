"""Read-only diagnostic for the APPS training CSV."""

import ast
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
csv.field_size_limit(sys.maxsize)

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "train.csv"
REPORT_PATH = BASE_DIR / "data" / "apps_dataset_diagnostic.json"
MAX_EXAMPLE_LENGTH = 500
MAX_EXAMPLES_PER_CATEGORY = 3


def _short(value: Any) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    text = text.replace("\r", "\\r").replace("\n", "\\n")
    if len(text) > MAX_EXAMPLE_LENGTH:
        return text[: MAX_EXAMPLE_LENGTH - 3] + "..."
    return text


def _is_python_literal_like(value: str) -> bool:
    try:
        parsed = ast.literal_eval(value)
    except (SyntaxError, ValueError, TypeError, MemoryError, RecursionError):
        return False
    return isinstance(parsed, (dict, list, tuple, set, str, int, float, bool, type(None)))


def classify_input_output(raw_value: str) -> tuple[str, Any]:
    value = (raw_value or "").strip()
    if not value:
        return "empty/missing", None

    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        if _is_python_literal_like(value):
            return "Python-literal-like structure", None
        return "malformed JSON", None

    if isinstance(parsed, list):
        return "JSON list", None

    if isinstance(parsed, dict):
        inputs = parsed.get("inputs")
        outputs = parsed.get("outputs")
        if isinstance(inputs, list) and isinstance(outputs, list):
            if all(isinstance(item, str) for item in inputs) and all(isinstance(item, str) for item in outputs):
                return "valid JSON object with string inputs/outputs", parsed
            return "valid JSON object with non-string inputs/outputs", None
        return "other", None

    return "other", None


def _normalized_text(value: str) -> str:
    return " ".join((value or "").split()).casefold()


def _derived_title(question: str) -> str:
    for line in (question or "").splitlines():
        title = line.strip()
        if title:
            return title[:200]
    return ""


def _deterministic_test_case_count(parsed: Any) -> int:
    if not isinstance(parsed, dict):
        return 0
    inputs = parsed.get("inputs")
    outputs = parsed.get("outputs")
    if not isinstance(inputs, list) or not isinstance(outputs, list) or len(inputs) == 0 or len(inputs) != len(outputs):
        return 0
    if not all(isinstance(item, str) for item in inputs + outputs):
        return 0
    return len(inputs)


def analyze() -> dict[str, Any]:
    if not CSV_PATH.exists():
        raise FileNotFoundError(CSV_PATH)

    rows: list[dict[str, str]] = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        required = {"problem_id", "question", "input_output", "difficulty"}
        missing = required - set(reader.fieldnames)
        if missing:
            raise ValueError(f"CSV is missing columns: {sorted(missing)}")
        rows.extend(reader)

    difficulty_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()
    examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    problem_ids: Counter[str] = Counter()
    titles: Counter[str] = Counter()
    derived_titles: Counter[str] = Counter()
    category_test_cases = Counter()
    total_valid_test_cases = 0
    one_case_problems = 0
    multiple_case_problems = 0
    potential_records = 0
    potential_test_cases = 0

    for row in rows:
        problem_id = (row.get("problem_id") or "").strip()
        question = (row.get("question") or "").strip()
        if problem_id:
            problem_ids[problem_id] += 1
        if question:
            titles[_normalized_text(question)] += 1
            derived_titles[_normalized_text(_derived_title(question))] += 1

    for row_number, row in enumerate(rows, start=2):
        difficulty = row.get("difficulty") or ""
        difficulty_counts[difficulty] += 1

        problem_id = (row.get("problem_id") or "").strip()
        question = (row.get("question") or "").strip()
        category, parsed = classify_input_output(row.get("input_output") or "")
        category_counts[category] += 1
        if len(examples[category]) < MAX_EXAMPLES_PER_CATEGORY:
            examples[category].append({
                "row": row_number,
                "problem_id": problem_id,
                "difficulty": difficulty,
                "input_output": _short(row.get("input_output") or ""),
            })

        case_count = _deterministic_test_case_count(parsed)
        if category == "valid JSON object with string inputs/outputs" and case_count:
            total_valid_test_cases += case_count
            category_test_cases["valid JSON object with string inputs/outputs"] += case_count
            if case_count == 1:
                one_case_problems += 1
            else:
                multiple_case_problems += 1

            # Only the literal labels are considered recognized. Other values
            # require an explicit mapping decision and are not guessed here.
            is_unique_problem_id = bool(problem_id) and problem_ids[problem_id] == 1
            is_unique_title = (
                bool(question)
                and titles[_normalized_text(question)] == 1
                and derived_titles[_normalized_text(_derived_title(question))] == 1
            )
            if difficulty.casefold() in {"easy", "medium", "hard"} and is_unique_problem_id and is_unique_title:
                potential_records += 1
                potential_test_cases += case_count

    duplicate_problem_id_count = sum(count - 1 for count in problem_ids.values() if count > 1)
    duplicate_title_count = sum(count - 1 for count in titles.values() if count > 1)
    duplicate_problem_id_values = sum(1 for count in problem_ids.values() if count > 1)
    duplicate_title_values = sum(1 for count in titles.values() if count > 1)
    duplicate_derived_title_count = sum(count - 1 for count in derived_titles.values() if count > 1)
    duplicate_derived_title_values = sum(1 for count in derived_titles.values() if count > 1)

    report = {
        "dataset": {"file": str(CSV_PATH), "total_questions": len(rows)},
        "difficulty": {
            "unique_values": [{"value": value, "count": count} for value, count in sorted(difficulty_counts.items())],
        },
        "input_output": {
            "category_counts": dict(sorted(category_counts.items())),
            "examples": dict(examples),
        },
        "duplicates": {
            "duplicate_problem_id_count": duplicate_problem_id_count,
            "duplicate_problem_id_value_count": duplicate_problem_id_values,
            "duplicate_question_title_count": duplicate_title_count,
            "duplicate_question_title_value_count": duplicate_title_values,
            "duplicate_derived_title_count": duplicate_derived_title_count,
            "duplicate_derived_title_value_count": duplicate_derived_title_values,
        },
        "test_cases": {
            "total_test_cases": total_valid_test_cases,
            "problems_with_1_test_case": one_case_problems,
            "problems_with_multiple_test_cases": multiple_case_problems,
        },
        "import_potential": {
            "potentially_importable_records": potential_records,
            "potentially_importable_test_cases": potential_test_cases,
            "difficulty_rule": "Only exact case-insensitive easy/medium/hard labels counted; no other values guessed.",
            "serialization_rule": "Only valid JSON objects with string inputs and outputs counted.",
            "duplicate_rule": "Duplicate problem_id and normalized question/title records excluded from potential import.",
        },
    }
    return report


def main() -> None:
    report = analyze()
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Total questions: {report['dataset']['total_questions']}")
    print("\nDifficulty values:")
    for item in report["difficulty"]["unique_values"]:
        print(f"  {json.dumps(item['value'], ensure_ascii=False)}: {item['count']}")
    print("\nINPUT_OUTPUT categories:")
    for category, count in report["input_output"]["category_counts"].items():
        print(f"  {category}: {count}")
        for example in report["input_output"]["examples"].get(category, []):
            print(f"    row {example['row']} ({example['problem_id']}): {example['input_output']}")
    print("\nDuplicates:")
    print(f"  duplicate problem_id count: {report['duplicates']['duplicate_problem_id_count']}")
    print(f"  duplicate exact question count: {report['duplicates']['duplicate_question_title_count']}")
    print(f"  duplicate derived title count: {report['duplicates']['duplicate_derived_title_count']}")
    print("\nTest cases:")
    for key, value in report["test_cases"].items():
        print(f"  {key}: {value}")
    print("\nImport potential:")
    print(f"  records: {report['import_potential']['potentially_importable_records']}")
    print(f"  test cases: {report['import_potential']['potentially_importable_test_cases']}")
    print(f"\nReport written to: {REPORT_PATH}")


if __name__ == "__main__":
    main()