"""User-specific persistable settings.

One row per user (unique constraint on user_id).
All toggle columns default to True so a new user gets sensible defaults.
"""
import datetime
import uuid

from sqlalchemy import Boolean, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ── Notification preferences ──────────────────────────────────────────
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    interview_reminders: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    job_alerts: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    study_reminders: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # ── Privacy / community ────────────────────────────────────────────────
    community_visibility: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # ── Appearance ────────────────────────────────────────────────────────
    theme: Mapped[str] = mapped_column(String(10), default="dark", nullable=False)

    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime,
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow,
        nullable=False,
    )

    user = relationship("User", back_populates="settings")

    __table_args__ = (
        UniqueConstraint("user_id", name="uq_user_settings_user_id"),
    )
