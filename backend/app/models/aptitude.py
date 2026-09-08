# app/models/aptitude.py
import datetime
import uuid
from sqlalchemy import String, Integer, Text, JSON, DateTime, ForeignKey, Boolean, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class AptitudeQuestion(Base):
    __tablename__ = "aptitude_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # 'Quantitative', 'Logical', 'Verbal'
    topic: Mapped[str] = mapped_column(String(100), nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[list] = mapped_column(JSON, nullable=False)
    correct_option_index: Mapped[int] = mapped_column(Integer, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=True)


class AptitudeAttempt(Base):
    __tablename__ = "aptitude_attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id: Mapped[str] = mapped_column(String(128), nullable=False)
    quiz_id: Mapped[str] = mapped_column(String(128), nullable=True)  # added for new schema
    question_id: Mapped[str] = mapped_column(String(36), nullable=False)
    question: Mapped[str] = mapped_column(Text, nullable=True)  # added: actual question text
    category: Mapped[str] = mapped_column(String(50), nullable=True)  # added
    topic: Mapped[str] = mapped_column(String(100), nullable=True)  # added
    difficulty: Mapped[str] = mapped_column(String(20), nullable=True)  # added
    selected_answer: Mapped[str] = mapped_column(String(20), nullable=False)
    correct_answer: Mapped[str] = mapped_column(String(255), nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    time_taken_seconds: Mapped[int] = mapped_column(Integer, nullable=True)  # added
    answered_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=True)  # added
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="aptitude_attempts")

    __table_args__ = (
        # Indices for common query patterns
        Index("idx_aptitude_attempts_user_id", "user_id"),
        Index("idx_aptitude_attempts_user_quiz", "user_id", "quiz_id"),
        Index("idx_aptitude_attempts_user_question", "user_id", "question_id"),
        # Unique constraint for idempotency: prevent duplicate records for same attempt
        UniqueConstraint("user_id", "quiz_id", "question_id", name="uq_aptitude_user_quiz_question"),
    )


class UserAptitudeQuiz(Base):
    __tablename__ = "user_aptitude_quizzes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    taken_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)