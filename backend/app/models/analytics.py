# app/models/analytics.py
import datetime
import uuid
from sqlalchemy import String, Integer, Date, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class UserAnalyticsLog(Base):
    __tablename__ = "user_analytics_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    log_date: Mapped[datetime.date] = mapped_column(Date, default=datetime.date.today)
    study_seconds: Mapped[int] = mapped_column(Integer, default=0)
    coding_problems_solved: Mapped[int] = mapped_column(Integer, default=0)
    mock_interviews_completed: Mapped[int] = mapped_column(Integer, default=0)
    readiness_score_on_date: Mapped[int] = mapped_column(Integer, default=50)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)