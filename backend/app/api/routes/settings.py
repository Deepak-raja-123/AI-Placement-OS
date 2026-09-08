"""User settings API.

Endpoints
---------
GET   /api/v1/settings/   — return the authenticated user's settings
                            (creates a default row if none exists yet)
PATCH /api/v1/settings/   — update one or more settings fields
"""
import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.user import User
from app.models.user_settings import UserSettings

router = APIRouter()


# ── Pydantic schema for PATCH body ────────────────────────────────────────────

class SettingsPatch(BaseModel):
    email_notifications: bool | None = None
    interview_reminders: bool | None = None
    job_alerts: bool | None = None
    study_reminders: bool | None = None
    community_visibility: bool | None = None
    theme: str | None = None


# ── helper ────────────────────────────────────────────────────────────────────

def _serialize(s: UserSettings) -> dict:
    return {
        "user_id": s.user_id,
        "email_notifications": s.email_notifications,
        "interview_reminders": s.interview_reminders,
        "job_alerts": s.job_alerts,
        "study_reminders": s.study_reminders,
        "community_visibility": s.community_visibility,
        "theme": s.theme,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }


async def _get_or_create_settings(
    user: User, db: AsyncSession
) -> UserSettings:
    """Return the user's settings row, creating defaults if it doesn't exist."""
    row = await db.scalar(
        select(UserSettings).where(UserSettings.user_id == user.id)
    )
    if row is None:
        row = UserSettings(user_id=user.id)
        db.add(row)
        await db.commit()
        await db.refresh(row)
    return row


# ── GET /settings/ ────────────────────────────────────────────────────────────

@router.get("/")
async def get_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Return the authenticated user's settings (creates defaults on first call)."""
    row = await _get_or_create_settings(current_user, db)
    return _serialize(row)


# ── PATCH /settings/ ──────────────────────────────────────────────────────────

@router.patch("/")
async def update_settings(
    payload: SettingsPatch,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Update one or more settings fields.  Only supplied fields are changed."""
    row = await _get_or_create_settings(current_user, db)

    changed = False
    if payload.email_notifications is not None:
        row.email_notifications = payload.email_notifications
        changed = True
    if payload.interview_reminders is not None:
        row.interview_reminders = payload.interview_reminders
        changed = True
    if payload.job_alerts is not None:
        row.job_alerts = payload.job_alerts
        changed = True
    if payload.study_reminders is not None:
        row.study_reminders = payload.study_reminders
        changed = True
    if payload.community_visibility is not None:
        row.community_visibility = payload.community_visibility
        changed = True
    if payload.theme is not None:
        allowed = {"dark", "light", "system"}
        if payload.theme not in allowed:
            from fastapi import HTTPException, status as http_status
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"theme must be one of {sorted(allowed)}.",
            )
        row.theme = payload.theme
        changed = True

    if changed:
        row.updated_at = datetime.datetime.utcnow()
        await db.commit()
        await db.refresh(row)

    return _serialize(row)
