"""Add external saved jobs."""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20260902_0900"
down_revision: Union[str, None] = "20260828_1200"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table("saved_jobs"):
        op.create_table(
            "saved_jobs",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("external_job_id", sa.String(255), nullable=False),
            sa.Column("title", sa.String(255), nullable=False),
            sa.Column("company", sa.String(255), nullable=False, server_default=""),
            sa.Column("location", sa.String(255), nullable=False, server_default=""),
            sa.Column("source", sa.String(50), nullable=False, server_default="adzuna"),
            sa.Column("job_url", sa.String(1000), nullable=False),
            sa.Column("job_data", sa.JSON(), nullable=False, server_default="{}"),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.UniqueConstraint("user_id", "external_job_id", name="uq_saved_jobs_user_external"),
        )
        op.create_index("ix_saved_jobs_user_id", "saved_jobs", ["user_id"])


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("saved_jobs"):
        op.drop_index("ix_saved_jobs_user_id", table_name="saved_jobs")
        op.drop_table("saved_jobs")