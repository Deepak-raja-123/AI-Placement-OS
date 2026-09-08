"""Add placement mini-game results.

Revision ID: 20260824_1200
Revises: 20260820_1400
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260824_1200"
down_revision: Union[str, None] = "20260820_1400"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table("game_results"):
        op.create_table(
            "game_results",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("game_type", sa.String(length=40), nullable=False),
            sa.Column("score", sa.Integer(), nullable=False),
            sa.Column("max_score", sa.Integer(), nullable=False),
            sa.Column("xp_earned", sa.Integer(), nullable=False),
            sa.Column("duration_ms", sa.Integer(), nullable=False),
            sa.Column("attempt_id", sa.String(length=64), nullable=False),
            sa.Column("played_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.UniqueConstraint("user_id", "attempt_id", name="uq_game_results_user_attempt"),
        )
        op.create_index("ix_game_results_user_id", "game_results", ["user_id"], unique=False)
    else:
        columns = {column["name"] for column in inspector.get_columns("game_results")}
        if "attempt_id" not in columns:
            op.add_column("game_results", sa.Column("attempt_id", sa.String(length=64), nullable=True))

    if not inspector.has_table("game_daily_completions"):
        op.create_table(
            "game_daily_completions",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("challenge_date", sa.Date(), nullable=False),
            sa.Column("score", sa.Integer(), nullable=False),
            sa.Column("xp_earned", sa.Integer(), nullable=False),
            sa.Column("completed_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.UniqueConstraint("user_id", "challenge_date", name="uq_game_daily_user_date"),
        )
        op.create_index("ix_game_daily_completions_user_id", "game_daily_completions", ["user_id"], unique=False)

    if not inspector.has_table("game_quiz_sessions"):
        op.create_table(
            "game_quiz_sessions",
            sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(length=36), nullable=False),
            sa.Column("game_type", sa.String(length=40), nullable=False),
            sa.Column("questions", sa.JSON(), nullable=False),
            sa.Column("score", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("started_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.Column("completed_at", sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        )
        op.create_index("ix_game_quiz_sessions_user_id", "game_quiz_sessions", ["user_id"], unique=False)


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("game_results"):
        op.drop_table("game_results")
    if inspector.has_table("game_quiz_sessions"):
        op.drop_table("game_quiz_sessions")
    if inspector.has_table("game_daily_completions"):
        op.drop_table("game_daily_completions")