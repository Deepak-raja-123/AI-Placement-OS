# app/models/roadmap.py
import datetime
import uuid
from sqlalchemy import String, Integer, ForeignKey, Boolean, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Roadmap(Base):
    __tablename__ = "roadmaps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    academic_year: Mapped[str] = mapped_column(String(50), nullable=False)
    target_company: Mapped[str] = mapped_column(String(100), nullable=False)
    modules: Mapped[list] = mapped_column(JSON, default=list) # Array of stages & topics
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

class UserRoadmapProgress(Base):
    __tablename__ = "user_roadmap_progress"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[str] = mapped_column(String(100), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=True)