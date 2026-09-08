"""Add fields required by the coding question model.

Revision ID: 20260819_2105
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260819_2105"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    existing_columns = {
        column["name"] for column in inspector.get_columns("coding_questions")
    }

    if "hints" not in existing_columns:
        op.add_column(
            "coding_questions",
            sa.Column(
                "hints",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'::json"),
            ),
        )

    if "starter_code" not in existing_columns:
        op.add_column(
            "coding_questions",
            sa.Column(
                "starter_code",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'{}'::json"),
            ),
        )

    if "xp_reward" not in existing_columns:
        op.add_column(
            "coding_questions",
            sa.Column(
                "xp_reward",
                sa.Integer(),
                nullable=False,
                server_default=sa.text("10"),
            ),
        )

    if "estimated_minutes" not in existing_columns:
        op.add_column(
            "coding_questions",
            sa.Column(
                "estimated_minutes",
                sa.Integer(),
                nullable=False,
                server_default=sa.text("20"),
            ),
        )


def downgrade() -> None:
    # This revision repairs an existing table conditionally. A destructive
    # downgrade could remove columns that predated the repair.
    pass