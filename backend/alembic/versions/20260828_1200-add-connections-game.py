"""Add Connections word-puzzle game tables.

Revision ID: 20260828_1200
Revises: 20260825_1100
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20260828_1200"
down_revision: Union[str, None] = "20260825_1100"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())

    # ------------------------------------------------------------------
    # connections_daily_completions
    # One row per user per calendar date – prevents duplicate XP farming.
    # Stores extra Connections-specific fields (mistakes, is_perfect,
    # puzzle_id) that do not fit in the generic game_results table.
    # ------------------------------------------------------------------
    if not inspector.has_table("connections_daily_completions"):
        op.create_table(
            "connections_daily_completions",
            sa.Column("id", sa.String(36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(36), nullable=False),
            sa.Column("puzzle_id", sa.String(64), nullable=False),
            sa.Column("challenge_date", sa.Date(), nullable=False),
            sa.Column("score", sa.Integer(), nullable=False),
            sa.Column("mistakes", sa.Integer(), nullable=False),
            sa.Column("duration_seconds", sa.Integer(), nullable=False),
            sa.Column("xp_earned", sa.Integer(), nullable=False),
            sa.Column("is_perfect", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("won", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("completed_at", sa.DateTime(), nullable=False,
                      server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.UniqueConstraint(
                "user_id", "challenge_date",
                name="uq_connections_daily_user_date",
            ),
        )
        op.create_index(
            "ix_connections_daily_completions_user_id",
            "connections_daily_completions",
            ["user_id"],
        )
        op.create_index(
            "ix_connections_daily_completions_date",
            "connections_daily_completions",
            ["challenge_date"],
        )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("connections_daily_completions"):
        op.drop_index(
            "ix_connections_daily_completions_date",
            table_name="connections_daily_completions",
        )
        op.drop_index(
            "ix_connections_daily_completions_user_id",
            table_name="connections_daily_completions",
        )
        op.drop_table("connections_daily_completions")
