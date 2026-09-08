"""Track analytics logs in the migration history."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260907_1000"
down_revision: Union[str, None] = "20260906_1000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if not sa.inspect(op.get_bind()).has_table("user_analytics_logs"):
        op.create_table(
            "user_analytics_logs",
            sa.Column("id", sa.String(36), primary_key=True, nullable=False),
            sa.Column("user_id", sa.String(36), nullable=False),
            sa.Column("activity_type", sa.String(30), nullable=False, server_default="readiness"),
            sa.Column("log_date", sa.Date(), nullable=False, server_default=sa.text("CURRENT_DATE")),
            sa.Column("study_seconds", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("coding_problems_solved", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("mock_interviews_completed", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("readiness_score_on_date", sa.Integer(), nullable=False, server_default=sa.text("50")),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        )
        op.create_index(
            "ix_user_analytics_logs_user_created",
            "user_analytics_logs",
            ["user_id", "created_at"],
        )
    else:
        columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("user_analytics_logs")}
        if "activity_type" not in columns:
            op.add_column(
                "user_analytics_logs",
                sa.Column("activity_type", sa.String(30), nullable=False, server_default="readiness"),
            )

        indexes = {index["name"] for index in sa.inspect(op.get_bind()).get_indexes("user_analytics_logs")}
        if "ix_user_analytics_logs_user_created" not in indexes:
            op.create_index(
                "ix_user_analytics_logs_user_created",
                "user_analytics_logs",
                ["user_id", "created_at"],
            )


def downgrade() -> None:
    if sa.inspect(op.get_bind()).has_table("user_analytics_logs"):
        indexes = {index["name"] for index in sa.inspect(op.get_bind()).get_indexes("user_analytics_logs")}
        if "ix_user_analytics_logs_user_created" in indexes:
            op.drop_index("ix_user_analytics_logs_user_created", table_name="user_analytics_logs")
        op.drop_table("user_analytics_logs")