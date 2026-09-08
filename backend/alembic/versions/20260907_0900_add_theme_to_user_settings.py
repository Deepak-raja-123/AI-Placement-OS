"""Add theme column to user_settings.

Revision ID: 20260907_0900
Revises: 20260906_1000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20260907_0900"
down_revision: Union[str, None] = "20260906_1000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("user_settings"):
        columns = {c["name"] for c in inspector.get_columns("user_settings")}
        if "theme" not in columns:
            op.add_column(
                "user_settings",
                sa.Column(
                    "theme",
                    sa.String(10),
                    nullable=False,
                    server_default="dark",
                ),
            )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("user_settings"):
        columns = {c["name"] for c in inspector.get_columns("user_settings")}
        if "theme" in columns:
            op.drop_column("user_settings", "theme")
