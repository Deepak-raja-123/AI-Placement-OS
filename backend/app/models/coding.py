# app/models/coding.py
import datetime
import uuid
from sqlalchemy import String, Integer, Text, ForeignKey, Float, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class CodingQuestion(Base):
    __tablename__ = "coding_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False) # 'Easy', 'Medium', 'Hard'
    topic: Mapped[str] = mapped_column(String(100), nullable=False) # 'Arrays', 'DP', etc.
    company_tags: Mapped[list] = mapped_column(JSON, default=list)
    sample_test_cases: Mapped[list] = mapped_column(JSON, default=list)
    hidden_test_cases: Mapped[list] = mapped_column(JSON, default=list)

class UserSubmission(Base):
    __tablename__ = "user_submissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[str] = mapped_column(String(36), ForeignKey("coding_questions.id", ondelete="CASCADE"), nullable=False)
    language: Mapped[str] = mapped_column(String(20), nullable=False)
    code: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False) # 'Accepted', 'Wrong Answer', etc.
    runtime_ms: Mapped[float] = mapped_column(Float, default=0.0)
    memory_mb: Mapped[float] = mapped_column(Float, default=0.0)
    submitted_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="submissions")
    question = relationship("CodingQuestion")