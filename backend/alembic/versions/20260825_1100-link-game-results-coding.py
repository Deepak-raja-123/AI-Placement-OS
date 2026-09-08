"""Link Code Sprint results to coding questions.

Revision ID: 20260825_1100
Revises: 20260825_1000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20260825_1100"
down_revision: Union[str, None] = "20260825_1000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    columns = {column["name"] for column in inspector.get_columns("game_results")}
    if "coding_question_id" not in columns:
        op.add_column("game_results", sa.Column("coding_question_id", sa.String(36), nullable=True))
        op.create_foreign_key("fk_game_results_coding_question", "game_results", "coding_questions", ["coding_question_id"], ["id"])
        op.create_index("ix_game_results_coding_question_id", "game_results", ["coding_question_id"])


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "coding_question_id" in {column["name"] for column in inspector.get_columns("game_results")}:
        op.drop_index("ix_game_results_coding_question_id", table_name="game_results")
        op.drop_constraint("fk_game_results_coding_question", "game_results", type_="foreignkey")
        op.drop_column("game_results", "coding_question_id")