"""Add notifications table (idempotent) and user_settings table.

The notifications table was previously only created via create_all at
startup and was never tracked by Alembic.  This migration makes it
official so the schema is reproducible.

Revision ID: 20260906_1000
Revises: 20260905_1000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20260906_1000"
down_revision: Union[str, None] = "20260905_1000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())

    # ── notifications ──────────────────────────────────────────────────────
    # May already exist if the app was run with create_all before this migration.
    if not inspector.has_table("notifications"):
        op.create_table(
            "notifications",
            sa.Column("id", sa.String(36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(36), nullable=False),
            sa.Column("title", sa.String(255), nullable=False),
            sa.Column("message", sa.String(500), nullable=False),
            sa.Column("notification_type", sa.String(50), nullable=False,
                      server_default="General"),
            sa.Column("is_read", sa.Boolean(), nullable=False,
                      server_default=sa.text("false")),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            ),
            sa.ForeignKeyConstraint(
                ["user_id"], ["users.id"], ondelete="CASCADE"
            ),
        )
        op.create_index(
            "ix_notifications_user_id", "notifications", ["user_id"]
        )
        op.create_index(
            "ix_notifications_created_at", "notifications", ["created_at"]
        )

    # ── user_settings ──────────────────────────────────────────────────────
    if not inspector.has_table("user_settings"):
        op.create_table(
            "user_settings",
            sa.Column("id", sa.String(36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(36), nullable=False),
            sa.Column("email_notifications", sa.Boolean(), nullable=False,
                      server_default=sa.text("true")),
            sa.Column("interview_reminders", sa.Boolean(), nullable=False,
                      server_default=sa.text("true")),
            sa.Column("job_alerts", sa.Boolean(), nullable=False,
                      server_default=sa.text("true")),
            sa.Column("study_reminders", sa.Boolean(), nullable=False,
                      server_default=sa.text("true")),
            sa.Column("community_visibility", sa.Boolean(), nullable=False,
                      server_default=sa.text("true")),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            ),
            sa.ForeignKeyConstraint(
                ["user_id"], ["users.id"], ondelete="CASCADE"
            ),
            sa.UniqueConstraint("user_id", name="uq_user_settings_user_id"),
        )
        op.create_index(
            "ix_user_settings_user_id", "user_settings", ["user_id"]
        )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("user_settings"):
        op.drop_index("ix_user_settings_user_id",
                      table_name="user_settings")
        op.drop_table("user_settings")
    if inspector.has_table("notifications"):
        op.drop_index("ix_notifications_created_at",
                      table_name="notifications")
        op.drop_index("ix_notifications_user_id",
                      table_name="notifications")
        op.drop_table("notifications")
