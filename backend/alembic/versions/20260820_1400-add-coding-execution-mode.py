"""Add explicit coding execution mode.

Revision ID: 20260820_1400
Revises: 20260820_1300
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260820_1400"
down_revision: Union[str, None] = "20260820_1300"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("coding_questions") and "execution_mode" not in {
        column["name"] for column in inspector.get_columns("coding_questions")
    }:
        op.add_column(
            "coding_questions",
            sa.Column("execution_mode", sa.String(length=20), nullable=False, server_default="standard"),
        )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("coding_questions") and "execution_mode" in {
        column["name"] for column in inspector.get_columns("coding_questions")
    }:
        op.drop_column("coding_questions", "execution_mode")