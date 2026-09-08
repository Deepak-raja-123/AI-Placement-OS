"""Add per-user coding draft table.

Revision ID: 20260820_1300
Revises: 20260820_1200
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260820_1300"
down_revision: Union[str, None] = "20260820_1200"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not inspector.has_table("coding_drafts"):
        op.create_table(
            "coding_drafts",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("problem_id", sa.String(length=36), nullable=False),
            sa.Column("language", sa.String(length=20), nullable=False),
            sa.Column("code", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["problem_id"], ["coding_questions.id"], ondelete="CASCADE"),
            sa.UniqueConstraint("user_id", "problem_id", "language", name="uq_user_problem_language_draft"),
        )

    if not inspector.has_index("coding_drafts", "ix_coding_drafts_user_id"):
        op.create_index(op.f("ix_coding_drafts_user_id"), "coding_drafts", ["user_id"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if inspector.has_table("coding_drafts"):
        op.drop_table("coding_drafts")