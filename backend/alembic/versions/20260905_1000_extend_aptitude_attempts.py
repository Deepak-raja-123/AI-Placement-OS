"""Extend aptitude_attempts table with persistent history fields."""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20260905_1000"
down_revision: Union[str, None] = "20260902_0900"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    
    if inspector.has_table("aptitude_attempts"):
        # Add new columns for persistent history
        existing_cols = {col["name"] for col in inspector.get_columns("aptitude_attempts")}
        
        if "quiz_id" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("quiz_id", sa.String(128), nullable=True))
        
        if "question" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("question", sa.Text(), nullable=True))
        
        if "category" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("category", sa.String(50), nullable=True))
        
        if "topic" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("topic", sa.String(100), nullable=True))
        
        if "difficulty" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("difficulty", sa.String(20), nullable=True))
        
        if "time_taken_seconds" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("time_taken_seconds", sa.Integer(), nullable=True))
        
        if "answered_at" not in existing_cols:
            op.add_column("aptitude_attempts", sa.Column("answered_at", sa.DateTime(), nullable=True))
        
        # Create indices for performance
        existing_indices = {idx["name"] for idx in inspector.get_indexes("aptitude_attempts")}
        
        if "idx_aptitude_attempts_user_id" not in existing_indices:
            op.create_index("idx_aptitude_attempts_user_id", "aptitude_attempts", ["user_id"])
        
        if "idx_aptitude_attempts_user_quiz" not in existing_indices:
            op.create_index("idx_aptitude_attempts_user_quiz", "aptitude_attempts", ["user_id", "quiz_id"])
        
        if "idx_aptitude_attempts_user_question" not in existing_indices:
            op.create_index("idx_aptitude_attempts_user_question", "aptitude_attempts", ["user_id", "question_id"])
        
        # Add unique constraint for idempotency (user, quiz, question must be unique)
        existing_constraints = {const["name"] for const in inspector.get_unique_constraints("aptitude_attempts")}
        
        if "uq_aptitude_user_quiz_question" not in existing_constraints:
            op.create_unique_constraint(
                "uq_aptitude_user_quiz_question",
                "aptitude_attempts",
                ["user_id", "quiz_id", "question_id"]
            )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    
    if inspector.has_table("aptitude_attempts"):
        # Drop constraint
        existing_constraints = {const["name"] for const in inspector.get_unique_constraints("aptitude_attempts")}
        if "uq_aptitude_user_quiz_question" in existing_constraints:
            op.drop_constraint("uq_aptitude_user_quiz_question", "aptitude_attempts", type_="unique")
        
        # Drop indices
        existing_indices = {idx["name"] for idx in inspector.get_indexes("aptitude_attempts")}
        if "idx_aptitude_attempts_user_question" in existing_indices:
            op.drop_index("idx_aptitude_attempts_user_question", table_name="aptitude_attempts")
        if "idx_aptitude_attempts_user_quiz" in existing_indices:
            op.drop_index("idx_aptitude_attempts_user_quiz", table_name="aptitude_attempts")
        if "idx_aptitude_attempts_user_id" in existing_indices:
            op.drop_index("idx_aptitude_attempts_user_id", table_name="aptitude_attempts")
        
        # Drop columns
        existing_cols = {col["name"] for col in inspector.get_columns("aptitude_attempts")}
        
        if "answered_at" in existing_cols:
            op.drop_column("aptitude_attempts", "answered_at")
        if "time_taken_seconds" in existing_cols:
            op.drop_column("aptitude_attempts", "time_taken_seconds")
        if "difficulty" in existing_cols:
            op.drop_column("aptitude_attempts", "difficulty")
        if "topic" in existing_cols:
            op.drop_column("aptitude_attempts", "topic")
        if "category" in existing_cols:
            op.drop_column("aptitude_attempts", "category")
        if "question" in existing_cols:
            op.drop_column("aptitude_attempts", "question")
        if "quiz_id" in existing_cols:
            op.drop_column("aptitude_attempts", "quiz_id")

