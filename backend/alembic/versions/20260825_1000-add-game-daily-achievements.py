"""Add persistent daily challenges and game achievements.

Revision ID: 20260825_1000
Revises: 20260825_0900
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20260825_1000"
down_revision: Union[str, None] = "20260825_0900"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table("daily_challenges"):
        op.create_table(
            "daily_challenges",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), nullable=False),
            sa.Column("challenge_date", sa.Date(), nullable=False),
            sa.Column("game_type", sa.String(40), nullable=False),
            sa.Column("session_id", sa.String(36), nullable=True),
            sa.Column("completed", sa.Boolean(), nullable=False),
            sa.Column("reward", sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["session_id"], ["game_sessions.id"]),
            sa.UniqueConstraint("user_id", "challenge_date", name="uq_daily_challenge_user_date"),
        )
        op.create_index("ix_daily_challenges_user_id", "daily_challenges", ["user_id"])
    if not inspector.has_table("game_achievements"):
        op.create_table(
            "game_achievements",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), nullable=False),
            sa.Column("achievement_key", sa.String(50), nullable=False),
            sa.Column("unlocked_at", sa.DateTime(), nullable=False),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
            sa.UniqueConstraint("user_id", "achievement_key", name="uq_game_achievement_user_key"),
        )
        op.create_index("ix_game_achievements_user_id", "game_achievements", ["user_id"])


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("game_achievements"):
        op.drop_table("game_achievements")
    if inspector.has_table("daily_challenges"):
        op.drop_table("daily_challenges")
