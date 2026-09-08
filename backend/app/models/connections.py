"""SQLAlchemy model for Connections daily game completions."""
import datetime
import uuid

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ConnectionsDailyCompletion(Base):
    """One record per user per calendar date.

    Stores Connections-specific fields (puzzle_id, mistakes, is_perfect)
    alongside the generic score / xp_earned columns.  The generic
    GameResult row is *also* written so that the existing leaderboard,
    history and stats queries continue to work unchanged.
    """

    __tablename__ = "connections_daily_completions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    puzzle_id: Mapped[str] = mapped_column(String(64), nullable=False)
    challenge_date: Mapped[datetime.date] = mapped_column(Date, nullable=False, index=True)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    mistakes: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    xp_earned: Mapped[int] = mapped_column(Integer, nullable=False)
    is_perfect: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    won: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    completed_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.datetime.utcnow
    )

    user = relationship("User", back_populates="connections_completions")

    __table_args__ = (
        UniqueConstraint(
            "user_id", "challenge_date",
            name="uq_connections_daily_user_date",
        ),
    )
