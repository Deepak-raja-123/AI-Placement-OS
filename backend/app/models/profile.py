# app/models/profile.py
import datetime
import uuid
from sqlalchemy import String, Float, Integer, ForeignKey, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    college: Mapped[str] = mapped_column(String(255), nullable=False)
    degree: Mapped[str] = mapped_column(String(100), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    current_year: Mapped[str] = mapped_column(String(50), nullable=False) # 'First Year', 'Second Year', etc.
    cgpa: Mapped[float] = mapped_column(Float, default=0.0)
    backlogs: Mapped[int] = mapped_column(Integer, default=0)

    programming_languages: Mapped[list] = mapped_column(JSON, default=list)
    technologies: Mapped[list] = mapped_column(JSON, default=list)
    known_skills: Mapped[list] = mapped_column(JSON, default=list)

    dream_company: Mapped[str] = mapped_column(String(100), nullable=False)
    dream_package: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. "15 LPA"
    available_daily_hours: Mapped[int] = mapped_column(Integer, default=4)

    coding_level: Mapped[str] = mapped_column(String(20), default="Intermediate")
    english_level: Mapped[str] = mapped_column(String(20), default="Intermediate")
    aptitude_level: Mapped[str] = mapped_column(String(20), default="Intermediate")

    overall_readiness_score: Mapped[int] = mapped_column(Integer, default=50)
    readiness_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)

    github_url: Mapped[str] = mapped_column(String(255), nullable=True)
    linkedin_url: Mapped[str] = mapped_column(String(255), nullable=True)
    portfolio_url: Mapped[str] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="profile")