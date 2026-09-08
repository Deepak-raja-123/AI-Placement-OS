# backend/import_apps_coding.py

import csv
import json
import sys
from collections import Counter
from pathlib import Path


# Allow APPS dataset JSON to contain very large integers.
# This only affects parsing of the dataset during this dry run.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

csv.field_size_limit(sys.maxsize)

# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

# Your actual dataset file
CSV_PATH = BASE_DIR / "data" / "train.csv"

# Dry-run report
REPORT_PATH = BASE_DIR / "data" / "apps_coding_import_report.json"


# ============================================================
# IMPORTANT:
# APPS contains very large CSV fields such as solutions,
# question text, and input_output.
# Increase Python CSV field limit.
# ============================================================

csv.field_size_limit(sys.maxsize)


# ============================================================
# DIFFICULTY NORMALIZATION
# ============================================================

def normalize_difficulty(value):
    """
    Convert clearly identifiable difficulty values into:
        Easy
        Medium
        Hard

    Unknown values are NOT guessed.
    """

    if value is None:
        return None

    value = str(value).strip().lower()

    if value in {
        "easy",
        "beginner",
        "basic",
    }:
        return "Easy"

    if value in {
        "medium",
        "moderate",
        "intermediate",
    }:
        return "Medium"

    if value in {
        "hard",
        "difficult",
        "advanced",
    }:
        return "Hard"

    return None


# ============================================================
# PARSE INPUT / OUTPUT
# ============================================================

def parse_input_output(value):
    """
    Parse the APPS input_output field.

    Expected structure:

    {
        "inputs": [
            "...",
            "..."
        ],
        "outputs": [
            "...",
            "..."
        ]
    }

    Returns:

        (test_cases, None)

    OR:

        (None, error_reason)
    """

    if value is None:
        return None, "missing_input_output"

    value = str(value).strip()

    if not value:
        return None, "empty_input_output"

    # --------------------------------------------------------
    # Parse JSON
    # --------------------------------------------------------

    try:
        data = json.loads(value)

    except json.JSONDecodeError:
        return None, "invalid_input_output_json"

    # --------------------------------------------------------
    # Must be an object
    # --------------------------------------------------------

    if not isinstance(data, dict):
        return None, "input_output_not_object"

    # --------------------------------------------------------
    # Get inputs / outputs
    # --------------------------------------------------------

    inputs = data.get("inputs")
    outputs = data.get("outputs")

    if not isinstance(inputs, list):
        return None, "inputs_not_list"

    if not isinstance(outputs, list):
        return None, "outputs_not_list"

    if len(inputs) == 0:
        return None, "no_test_cases"

    # --------------------------------------------------------
    # Number of inputs must equal outputs
    # --------------------------------------------------------

    if len(inputs) != len(outputs):
        return None, "input_output_length_mismatch"

    test_cases = []

    # --------------------------------------------------------
    # Validate each test case
    # --------------------------------------------------------

    for index, (input_value, output_value) in enumerate(
        zip(inputs, outputs),
        start=1,
    ):

        # Input must already be a string.
        # We do NOT invent serialization.
        if not isinstance(input_value, str):
            return (
                None,
                f"test_case_{index}_input_not_string",
            )

        # Output must already be a string.
        if not isinstance(output_value, str):
            return (
                None,
                f"test_case_{index}_output_not_string",
            )

        test_cases.append(
            {
                "input": input_value,
                "expected_output": output_value,
            }
        )

    return test_cases, None


# ============================================================
# CREATE TITLE
# ============================================================

def normalize_title(question):
    """
    APPS does not always provide a separate title.

    Use the first meaningful line of the question
    as a temporary title for analysis.

    We do NOT modify the original question.
    """

    if not question:
        return None

    lines = [
        line.strip()
        for line in str(question).splitlines()
        if line.strip()
    ]

    if not lines:
        return None

    title = lines[0]

    # Prevent extremely large titles.
    if len(title) > 200:
        title = title[:197] + "..."

    return title


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("AI PLACEMENT OS - APPS CODING DATASET DRY RUN")
    print("=" * 70)

    print()
    print("IMPORTANT:")
    print("This script ONLY analyzes the dataset.")
    print("It will NOT modify the database.")
    print()

    # ========================================================
    # CHECK DATASET
    # ========================================================

    if not CSV_PATH.exists():

        print("ERROR: Dataset not found:")
        print()

        print(CSV_PATH)

        print()
        print("Expected location:")
        print()

        print(
            "backend/data/train.csv"
        )

        return

    print(f"Dataset: {CSV_PATH}")

    # ========================================================
    # READ CSV
    # ========================================================

    print()
    print("Reading CSV...")

    try:

        with CSV_PATH.open(
            "r",
            encoding="utf-8",
            errors="replace",
            newline="",
        ) as file:

            reader = csv.DictReader(file)

            # Make sure headers exist.
            if reader.fieldnames is None:

                print()
                print("ERROR: CSV has no header row.")
                return

            print()
            print("CSV columns:")

            for column in reader.fieldnames:
                print(f"  - {column}")

            rows = list(reader)

    except csv.Error as error:

        print()
        print("CSV ERROR:")
        print(error)

        return

    except Exception as error:

        print()
        print("ERROR while reading CSV:")
        print(error)

        return

    # ========================================================
    # DATASET COUNT
    # ========================================================

    total_questions = len(rows)

    print()
    print(f"Dataset questions: {total_questions}")

    # ========================================================
    # COUNTERS
    # ========================================================

    difficulty_counts = Counter()

    rejection_reasons = Counter()

    valid_input_output = 0

    invalid_input_output = 0

    missing_questions = 0

    duplicate_titles = 0

    missing_problem_id = 0

    ready_for_import = 0

    total_test_cases = 0

    problems_with_multiple_test_cases = 0

    starter_code_available = 0

    solutions_available = 0

    # ========================================================
    # DUPLICATE TRACKING
    # ========================================================

    seen_titles = set()

    seen_problem_ids = set()

    # ========================================================
    # PREVIEW
    # ========================================================

    preview = []

    # ========================================================
    # PROCESSED RECORDS
    # ========================================================

    processed_records = []

    # ========================================================
    # PROCESS EACH QUESTION
    # ========================================================

    for row_number, row in enumerate(
        rows,
        start=2,
    ):

        problem_id = (
            row.get("problem_id") or ""
        ).strip()

        question = (
            row.get("question") or ""
        ).strip()

        difficulty_raw = (
            row.get("difficulty") or ""
        ).strip()

        input_output = (
            row.get("input_output") or ""
        ).strip()

        starter_code = (
            row.get("starter_code") or ""
        ).strip()

        solutions = (
            row.get("solutions") or ""
        ).strip()

        url = (
            row.get("url") or ""
        ).strip()

        # ====================================================
        # PROBLEM ID
        # ====================================================

        if not problem_id:

            missing_problem_id += 1

            rejection_reasons[
                "missing_problem_id"
            ] += 1

            continue

        if problem_id in seen_problem_ids:

            rejection_reasons[
                "duplicate_problem_id"
            ] += 1

            continue

        seen_problem_ids.add(problem_id)

        # ====================================================
        # QUESTION
        # ====================================================

        if not question:

            missing_questions += 1

            rejection_reasons[
                "missing_question"
            ] += 1

            continue

        # ====================================================
        # TITLE
        # ====================================================

        title = normalize_title(question)

        if not title:

            missing_questions += 1

            rejection_reasons[
                "missing_title"
            ] += 1

            continue

        # ====================================================
        # DUPLICATE TITLE
        # ====================================================

        normalized_title = (
            title.lower()
            .strip()
        )

        if normalized_title in seen_titles:

            duplicate_titles += 1

            rejection_reasons[
                "duplicate_title_in_dataset"
            ] += 1

            continue

        seen_titles.add(normalized_title)

        # ====================================================
        # DIFFICULTY
        # ====================================================

        difficulty = normalize_difficulty(
            difficulty_raw
        )

        if difficulty:

            difficulty_counts[
                difficulty
            ] += 1

        else:

            difficulty_counts[
                "Unknown"
            ] += 1

            rejection_reasons[
                "unknown_difficulty"
            ] += 1

        # ====================================================
        # STARTER CODE
        # ====================================================

        if starter_code:

            starter_code_available += 1

        # ====================================================
        # SOLUTIONS
        # ====================================================

        if solutions:

            solutions_available += 1

        # ====================================================
        # INPUT / OUTPUT
        # ====================================================

        test_cases, error = parse_input_output(
            input_output
        )

        if error:

            invalid_input_output += 1

            rejection_reasons[
                error
            ] += 1

            continue

        # ====================================================
        # VALID TEST CASES
        # ====================================================

        valid_input_output += 1

        total_test_cases += len(
            test_cases
        )

        if len(test_cases) > 1:

            problems_with_multiple_test_cases += 1

        # ====================================================
        # IMPORT READINESS
        # ====================================================

        # We require:
        #
        # 1. Question
        # 2. Problem ID
        # 3. Valid difficulty
        # 4. At least one test case
        #
        # We do NOT require starter code because
        # some valid problems may not have it.

        if (
            problem_id
            and question
            and difficulty
            and test_cases
        ):

            ready_for_import += 1

            processed_records.append(
                {
                    "problem_id": problem_id,
                    "title": title,
                    "description": question,
                    "difficulty": difficulty,
                    "test_cases": test_cases,
                    "starter_code": starter_code,
                    "url": url,
                }
            )

            # =================================================
            # PREVIEW FIRST 10
            # =================================================

            if len(preview) < 10:

                preview.append(
                    {
                        "problem_id": problem_id,
                        "title": title,
                        "difficulty": difficulty,
                        "test_case_count": len(
                            test_cases
                        ),
                        "starter_code_available": bool(
                            starter_code
                        ),
                        "url": url,
                        "first_test_case": test_cases[
                            0
                        ],
                    }
                )

    # ========================================================
    # REPORT
    # ========================================================

    report = {

        "dry_run": True,

        "database_changes": 0,

        "dataset": {
            "file": str(CSV_PATH),
            "total_questions": total_questions,
        },

        "difficulty": {
            "Easy": difficulty_counts[
                "Easy"
            ],
            "Medium": difficulty_counts[
                "Medium"
            ],
            "Hard": difficulty_counts[
                "Hard"
            ],
            "Unknown": difficulty_counts[
                "Unknown"
            ],
        },

        "validation": {

            "valid_input_output":
                valid_input_output,

            "invalid_input_output":
                invalid_input_output,

            "total_test_cases":
                total_test_cases,

            "problems_with_multiple_test_cases":
                problems_with_multiple_test_cases,

            "missing_questions":
                missing_questions,

            "missing_problem_id":
                missing_problem_id,

            "duplicate_titles":
                duplicate_titles,

            "ready_for_import":
                ready_for_import,

            "starter_code_available":
                starter_code_available,

            "solutions_available":
                solutions_available,
        },

        "rejection_reasons":
            dict(rejection_reasons),

        "preview":
            preview,
    }

    # ========================================================
    # SAVE REPORT
    # ========================================================

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORT_PATH.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # ========================================================
    # PRINT SUMMARY
    # ========================================================

    print()
    print("=" * 70)
    print("DRY RUN SUMMARY")
    print("=" * 70)

    print()
    print(
        f"Dataset questions:       "
        f"{total_questions}"
    )

    print()
    print("Difficulty:")

    print(
        f"  Easy:                  "
        f"{difficulty_counts['Easy']}"
    )

    print(
        f"  Medium:                "
        f"{difficulty_counts['Medium']}"
    )

    print(
        f"  Hard:                  "
        f"{difficulty_counts['Hard']}"
    )

    print(
        f"  Unknown:               "
        f"{difficulty_counts['Unknown']}"
    )

    print()
    print("Validation:")

    print(
        f"  Valid input/output:    "
        f"{valid_input_output}"
    )

    print(
        f"  Invalid input/output:  "
        f"{invalid_input_output}"
    )

    print(
        f"  Total test cases:      "
        f"{total_test_cases}"
    )

    print(
        f"  Multiple-test problems: "
        f"{problems_with_multiple_test_cases}"
    )

    print(
        f"  Missing questions:     "
        f"{missing_questions}"
    )

    print(
        f"  Missing problem IDs:   "
        f"{missing_problem_id}"
    )

    print(
        f"  Duplicate titles:      "
        f"{duplicate_titles}"
    )

    print()
    print(
        f"Starter code available: "
        f"{starter_code_available}"
    )

    print(
        f"Solutions available:    "
        f"{solutions_available}"
    )

    print()
    print(
        f"Ready for import:       "
        f"{ready_for_import}"
    )

    print()
    print(
        "Database changes:       0"
    )

    print()
    print(
        "Report saved to:"
    )

    print(
        REPORT_PATH
    )

    # ========================================================
    # PREVIEW
    # ========================================================

    if preview:

        print()
        print("=" * 70)
        print("FIRST 10 IMPORTABLE QUESTIONS")
        print("=" * 70)

        for index, item in enumerate(
            preview,
            start=1,
        ):

            print()
            print(
                f"[{index}] "
                f"{item['title']}"
            )

            print(
                f"Problem ID: "
                f"{item['problem_id']}"
            )

            print(
                f"Difficulty: "
                f"{item['difficulty']}"
            )

            print(
                f"Test cases: "
                f"{item['test_case_count']}"
            )

            print(
                "Starter code: "
                + (
                    "Yes"
                    if item[
                        "starter_code_available"
                    ]
                    else "No"
                )
            )

            print()
            print("First input:")

            print(
                repr(
                    item[
                        "first_test_case"
                    ][
                        "input"
                    ]
                )
            )

            print()
            print("Expected output:")

            print(
                repr(
                    item[
                        "first_test_case"
                    ][
                        "expected_output"
                    ]
                )
            )

    else:

        print()
        print(
            "No questions are currently "
            "ready for import."
        )

    # ========================================================
    # FINAL SAFETY MESSAGE
    # ========================================================

    print()
    print("=" * 70)
    print(
        "DRY RUN COMPLETE"
    )
    print(
        "DATABASE WAS NOT MODIFIED"
    )
    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()