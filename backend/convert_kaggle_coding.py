"""Convert only deterministic Kaggle cases to the existing stdin/stdout format."""

import json
from collections import Counter
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).parent
STAGING_PATH = BASE_DIR / "data" / "coding_kaggle_staging.json"
OUTPUT_PATH = BASE_DIR / "data" / "coding_kaggle_conversion_v2.json"
REPORT_PATH = BASE_DIR / "data" / "coding_kaggle_conversion_v2_report.json"


SCALAR_TYPES = (str, int, float, bool)


def _type_name(value: Any) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if value is None:
        return "null"
    return type(value).__name__


def _as_executor_string(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _convert_case(case: Any) -> tuple[dict[str, str] | None, list[str]]:
    if not isinstance(case, dict):
        return None, ["unsupported test-case format"]

    if "expected_output" not in case:
        return None, ["missing expected output"]

    input_value = case.get("input")
    expected_value = case.get("expected_output")

    if not isinstance(input_value, SCALAR_TYPES):
        return None, [
            f"ambiguous structured input ({_type_name(input_value)})",
            "function-style problem without deterministic stdin conversion",
        ]

    if not isinstance(expected_value, SCALAR_TYPES):
        return None, [f"ambiguous output serialization ({_type_name(expected_value)})"]

    return {
        "input": _as_executor_string(input_value),
        "expected_output": _as_executor_string(expected_value),
    }, []


def _problem_duplicate_key(problem: dict[str, Any]) -> tuple[str, str]:
    return (
        str(problem.get("title", "")).strip().casefold(),
        str(problem.get("description", "")).strip().casefold(),
    )


def convert() -> tuple[dict[str, Any], dict[str, Any]]:
    with STAGING_PATH.open(encoding="utf-8") as source:
        source_data = json.load(source)

    problems = source_data.get("problems")
    if not isinstance(problems, list):
        raise ValueError("coding_kaggle_staging.json must contain a problems list")

    output_problems: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()
    seen_keys: set[tuple[str, str]] = set()
    successful_problems = 0
    converted_cases = 0
    needs_review_problems = 0
    needs_review_cases = 0
    unsupported_format_cases = 0
    invalid_problems = 0
    duplicate_problems = 0

    for problem in problems:
        record = dict(problem) if isinstance(problem, dict) else {"original_record": problem}
        record["converted_test_cases"] = []
        record_reasons: list[str] = []

        if not isinstance(problem, dict):
            record["conversion_status"] = "invalid"
            record_reasons.append("invalid problem record")
            invalid_problems += 1
            output_problems.append(record)
            reason_counts.update(record_reasons)
            continue

        required_fields = ("title", "description", "difficulty", "original_test_cases")
        missing_fields = [field for field in required_fields if field not in problem or problem[field] in (None, "")]
        if missing_fields or not isinstance(problem.get("original_test_cases"), list):
            record["conversion_status"] = "invalid"
            if missing_fields:
                record_reasons.append("missing required metadata: " + ", ".join(missing_fields))
            if not isinstance(problem.get("original_test_cases"), list):
                record_reasons.append("unsupported test-case format")
            record["conversion_reasons"] = record_reasons
            invalid_problems += 1
            output_problems.append(record)
            reason_counts.update(record_reasons)
            continue

        key = _problem_duplicate_key(problem)
        if key in seen_keys:
            duplicate_problems += 1
            record_reasons.append("duplicate title or description within Kaggle dataset")
        seen_keys.add(key)

        if problem.get("topic") is None:
            record_reasons.append("missing required metadata: topic")

        for case in problem["original_test_cases"]:
            converted, reasons = _convert_case(case)
            if converted is not None:
                record["converted_test_cases"].append({
                    "conversion_status": "converted",
                    "converted": converted,
                    "original": case,
                })
                converted_cases += 1
            else:
                case_reasons = sorted(set(reasons))
                record["converted_test_cases"].append({
                    "conversion_status": "needs_review",
                    "converted": None,
                    "original": case,
                    "reasons": case_reasons,
                })
                needs_review_cases += 1
                unsupported_format_cases += 1
                reason_counts.update(case_reasons)

        if record_reasons or any(
            case["conversion_status"] == "needs_review"
            for case in record["converted_test_cases"]
        ):
            record["conversion_status"] = "needs_review"
            needs_review_problems += 1
            reason_counts.update(record_reasons)
        else:
            record["conversion_status"] = "converted"
            successful_problems += 1

        record["conversion_reasons"] = sorted(set(record_reasons))
        output_problems.append(record)

    output = {
        "source_file": STAGING_PATH.name,
        "problems": output_problems,
    }
    report = {
        "total_problems": len(problems),
        "total_test_cases": sum(len(p.get("original_test_cases", [])) for p in problems if isinstance(p, dict)),
        "successfully_converted_problems": successful_problems,
        "successfully_converted_test_cases": converted_cases,
        "needs_review_problems": needs_review_problems,
        "needs_review_test_cases": needs_review_cases,
        "invalid_problems": invalid_problems,
        "duplicate_problems": duplicate_problems,
        "unsupported_formats": unsupported_format_cases,
        "rejection_reasons": [
            {"reason": reason, "count": count}
            for reason, count in sorted(reason_counts.items())
        ],
        "database_changes": 0,
        "conversion_policy": (
            "Only scalar values already represented in the dataset were converted "
            "to strings. Structured values remain needs_review because the dataset "
            "does not define stdin/stdout serialization."
        ),
    }
    return output, report


def main() -> None:
    output, report = convert()
    with OUTPUT_PATH.open("w", encoding="utf-8") as target:
        json.dump(output, target, indent=2)
    with REPORT_PATH.open("w", encoding="utf-8") as target:
        json.dump(report, target, indent=2)

    print(f"Total problems: {report['total_problems']}")
    print(f"Total test cases: {report['total_test_cases']}")
    print(f"Successfully converted problems: {report['successfully_converted_problems']}")
    print(f"Successfully converted test cases: {report['successfully_converted_test_cases']}")
    print(f"Needs review problems: {report['needs_review_problems']}")
    print(f"Needs review test cases: {report['needs_review_test_cases']}")
    print(f"Invalid problems: {report['invalid_problems']}")
    print(f"Duplicate problems: {report['duplicate_problems']}")
    print(f"Unsupported formats: {report['unsupported_formats']}")
    print("Database changes: 0")


if __name__ == "__main__":
    main()