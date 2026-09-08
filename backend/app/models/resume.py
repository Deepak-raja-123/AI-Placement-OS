# app/models/resume.py
import datetime
import uuid
from sqlalchemy import String, Integer, Text, JSON, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class ResumeAnalysis(Base):
    __tablename__ = "resume_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    resume_file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    ats_score: Mapped[int] = mapped_column(Integer, default=0)
    keyword_match_percentage: Mapped[int] = mapped_column(Integer, default=0)
    matched_keywords: Mapped[list] = mapped_column(JSON, default=list)
    missing_keywords: Mapped[list] = mapped_column(JSON, default=list)
    ai_suggestions: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)