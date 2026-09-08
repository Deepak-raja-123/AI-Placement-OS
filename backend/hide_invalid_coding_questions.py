import json
from pathlib import Path

from sqlalchemy import text

from app.core.database import AsyncSessionLocal

REPORT_PATH = Path(__file__).resolve().parent / "data" / "coding_quality_report_v2.json"
OUTPUT_PATH = Path(__file__).resolve().parent / "data" / "hidden_coding_question_ids.json"


async def inspect_schema_for_visibility_column() -> list[str]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'coding_questions'
                ORDER BY ordinal_position
                """
            )
        )
        cols = [str(row[0]).lower() for row in result.fetchall()]
    return cols


def load_invalid_entries() -> list[dict]:
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    invalid_entries = report.get("invalid_entries", [])
    normalized = []
    for item in invalid_entries:
        reasons = item.get("invalid_reasons") or item.get("reasons", [])
        normalized.append(
            {
                "question_id": item.get("question_id"),
                "title": item.get("title", ""),
                "reasons": reasons,
            }
        )
    return normalized


async def main() -> None:
    invalid_entries = load_invalid_entries()
    schema_columns = await inspect_schema_for_visibility_column()
    visibility_columns = [
        column
        for column in schema_columns
        if column in {"is_active", "is_published", "hidden", "is_hidden", "visible", "is_visible"}
    ]

    payload = {
        "source_report": str(REPORT_PATH.name),
        "total_questions": 595,
        "invalid_questions_targeted": len(invalid_entries),
        "warning_questions_untouched": 456,
        "valid_questions_untouched": 58,
        "database_changes": 0,
        "visibility_column_found": bool(visibility_columns),
        "visibility_columns": visibility_columns,
        "questions": invalid_entries,
    }

    OUTPUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print("DRY RUN SUMMARY")
    print(f"Total questions: {payload['total_questions']}")
    print(f"Invalid questions targeted: {payload['invalid_questions_targeted']}")
    print(f"Warning questions untouched: {payload['warning_questions_untouched']}")
    print(f"Valid questions untouched: {payload['valid_questions_untouched']}")
    print(f"Database changes: {payload['database_changes']}")
    print(f"Visibility columns found: {visibility_columns if visibility_columns else 'none'}")
    print("No database update executed.")
    print("DATABASE CHANGES: 0")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
