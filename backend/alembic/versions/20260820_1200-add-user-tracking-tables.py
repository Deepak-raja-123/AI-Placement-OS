"""Add per-user aptitude and coding tracking tables.

Revision ID: 20260820_1200
Revises: 20260819_2105
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260820_1200"
down_revision: Union[str, None] = "20260819_2105"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not inspector.has_table("aptitude_attempts"):
        op.create_table(
            "aptitude_attempts",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("session_id", sa.String(length=128), nullable=False),
            sa.Column("question_id", sa.String(length=36), nullable=False),
            sa.Column("selected_answer", sa.String(length=20), nullable=False),
            sa.Column("correct_answer", sa.String(length=255), nullable=False),
            sa.Column("is_correct", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("score", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        )

    if not inspector.has_table("coding_submissions"):
        op.create_table(
            "coding_submissions",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("problem_id", sa.String(length=36), nullable=False),
            sa.Column("language", sa.String(length=20), nullable=False),
            sa.Column("code", sa.Text(), nullable=False),
            sa.Column("status", sa.String(length=50), nullable=False),
            sa.Column("score", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["problem_id"], ["coding_questions.id"], ondelete="CASCADE"),
        )

    if not inspector.has_index("aptitude_attempts", "ix_aptitude_attempts_user_id"):
        op.create_index(op.f("ix_aptitude_attempts_user_id"), "aptitude_attempts", ["user_id"], unique=False)

    if not inspector.has_index("coding_submissions", "ix_coding_submissions_user_id"):
        op.create_index(op.f("ix_coding_submissions_user_id"), "coding_submissions", ["user_id"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if inspector.has_table("coding_submissions"):
        op.drop_table("coding_submissions")

    if inspector.has_table("aptitude_attempts"):
        op.drop_table("aptitude_attempts")
