"""Read-only analysis of CodingQuestion schema compatibility with APPS."""

import asyncio
import json
from collections import Counter
from pathlib import Path
from typing import Any

from sqlalchemy import inspect, select

from app.core.database import AsyncSessionLocal, engine
from app.models.coding import CodingQuestion


BASE_DIR = Path(__file__).resolve().parent
CANDIDATES_PATH = BASE_DIR / "data" / "apps_coding_candidates.json"
REPORT_PATH = BASE_DIR / "data" / "coding_schema_analysis.json"


def _column_metadata() -> dict[str, Any]:
    mapper = inspect(CodingQuestion)
    columns: dict[str, Any] = {}
    for column in mapper.columns:
        default = column.default.arg if column.default is not None and not column.default.is_callable else None
        columns[column.name] = {
            "sql_type": str(column.type),
            "nullable": column.nullable,
            "required_not_null": not column.nullable,
            "has_python_default": column.default is not None,
            "python_default": repr(default) if default is not None else None,
            "has_server_default": column.server_default is not None,
            "server_default": str(column.server_default.arg) if column.server_default is not None else None,
        }
    return columns


def _safe_example(question: CodingQuestion) -> dict[str, Any]:
    return {
        "id": question.id,
        "title": question.title,
        "difficulty": question.difficulty,
        "topic": question.topic,
        "company_tags": question.company_tags or [],
        "hints_count": len(question.hints or []),
        "starter_code_languages": sorted((question.starter_code or {}).keys()) if isinstance(question.starter_code, dict) else [],
        "sample_test_cases_count": len(question.sample_test_cases or []),
        "hidden_test_cases_count": len(question.hidden_test_cases or []),
        "xp_reward": question.xp_reward,
        "estimated_minutes": question.estimated_minutes,
        "execution_mode": question.execution_mode,
    }


def _candidate_summary(candidates: list[dict[str, Any]], columns: dict[str, Any]) -> dict[str, Any]:
    difficulty_counts = Counter(candidate.get("difficulty") for candidate in candidates)
    missing_fields = Counter()
    starter_code_shapes = Counter()
    test_case_issues = 0

    for candidate in candidates:
        for field in ("problem_id", "title", "question", "difficulty"):
            if not candidate.get(field):
                missing_fields[field] += 1
        if not candidate.get("topic"):
            missing_fields["topic"] += 1
        starter_code = candidate.get("starter_code")
        starter_code_shapes[type(starter_code).__name__] += 1
        test_cases = candidate.get("test_cases")
        if not isinstance(test_cases, list) or any(
            not isinstance(case, dict)
            or not isinstance(case.get("input"), str)
            or not isinstance(case.get("expected_output"), str)
            for case in (test_cases or [])
        ):
            test_case_issues += 1

    return {
        "total_candidates": len(candidates),
        "difficulty_values": dict(sorted(difficulty_counts.items(), key=lambda item: str(item[0]))),
        "missing_candidate_fields": dict(sorted(missing_fields.items())),
        "starter_code_shapes": dict(starter_code_shapes),
        "test_case_problems": test_case_issues,
        "model_required_not_null_fields": [
            name for name, metadata in columns.items() if metadata["required_not_null"]
        ],
        "model_defaulted_fields": [
            name for name, metadata in columns.items()
            if metadata["has_python_default"] or metadata["has_server_default"]
        ],
    }


async def analyze() -> dict[str, Any]:
    with CANDIDATES_PATH.open(encoding="utf-8") as source:
        candidates = json.load(source).get("candidates", [])

    columns = _column_metadata()
    async with engine.connect() as connection:
        database_constraints = await connection.run_sync(
            lambda sync_connection: {
                "check_constraints": [str(item.get("sqltext")) for item in inspect(sync_connection).get_check_constraints("coding_questions")],
                "unique_constraints": [item.get("name") for item in inspect(sync_connection).get_unique_constraints("coding_questions")],
            }
        )

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(CodingQuestion).order_by(CodingQuestion.id).limit(3)
        )
        examples = [_safe_example(question) for question in result.scalars().all()]
        total_result = await session.execute(select(CodingQuestion.id))
        total_existing = len(total_result.all())
        difficulty_result = await session.execute(select(CodingQuestion.difficulty))
        database_difficulties = Counter(row[0] for row in difficulty_result.all())
        all_result = await session.execute(select(CodingQuestion))
        all_questions = all_result.scalars().all()

    field_population = {}
    for field in (
        "topic", "company_tags", "hints", "starter_code", "sample_test_cases",
        "hidden_test_cases", "xp_reward", "estimated_minutes", "execution_mode",
    ):
        values = [getattr(question, field) for question in all_questions]
        field_population[field] = {
            "non_null_count": sum(value is not None for value in values),
            "non_empty_count": sum(bool(value) for value in values),
            "value_types": dict(Counter(type(value).__name__ for value in values)),
        }

    report = {
        "database_changes": 0,
        "current_difficulty_schema": {
            "model_column": columns["difficulty"],
            "documented_values": ["Easy", "Medium", "Hard"],
            "database_check_constraints": database_constraints["check_constraints"],
            "database_values": dict(sorted(database_difficulties.items())),
            "effective_observation": "SQLAlchemy model uses String(20), not an Enum; the model comment documents Easy/Medium/Hard.",
        },
        "required_fields": {
            name: metadata for name, metadata in columns.items() if metadata["required_not_null"]
        },
        "defaults": {
            name: metadata for name, metadata in columns.items()
            if metadata["has_python_default"] or metadata["has_server_default"]
        },
        "existing_question_examples": examples,
        "existing_questions": {
            "count": total_existing,
            "field_population": field_population,
            "source": "current coding_questions table; public coding-question fields only",
        },
        "apps_compatibility": _candidate_summary(candidates, columns),
        "exact_blockers": [
            "APPS difficulty values competition/interview/introductory are outside the model's documented Easy/Medium/Hard values; no mapping was invented.",
            "All APPS candidates omit topic, which is NOT NULL in CodingQuestion.",
            "Non-empty APPS starter_code values are strings, while existing seeded records use a language-keyed JSON dict.",
        ],
        "schema_options": {
            "A": "Add a separate source_difficulty/category field and preserve the existing difficulty semantics.",
            "B": "Extend the existing difficulty enum/constraint or documented allowed values to include APPS categories.",
            "C": "Map APPS categories to Easy/Medium/Hard only if the application design explicitly defines and supports that mapping.",
            "selected": None,
            "decision": "No option selected automatically; schema/design decision required before import.",
        },
        "recommended_schema_change": {
            "status": "not selected",
            "recommendation": "Preserve APPS categories in a separate source category field if product semantics require both APPS categories and the existing difficulty scale; confirm this design before changing the schema.",
        },
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> None:
    report = asyncio.run(analyze())
    print(f"Existing CodingQuestion records: {report['existing_questions']['count']}")
    print(f"APPS candidates: {report['apps_compatibility']['total_candidates']}")
    print(f"APPS difficulty values: {report['apps_compatibility']['difficulty_values']}")
    print(f"Required fields: {list(report['required_fields'])}")
    print(f"Exact blockers: {len(report['exact_blockers'])}")
    print("Schema option selected: None")
    print("DATABASE CHANGES: 0")
    print(f"Report written to: {REPORT_PATH}")


if __name__ == "__main__":
    main()