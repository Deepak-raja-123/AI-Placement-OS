"""Notifications API.

All endpoints are scoped to the currently-authenticated user — a user
can never read or modify another user's notifications.

Endpoints
---------
GET    /api/v1/notifications/                — list user's notifications
PATCH  /api/v1/notifications/{id}/read       — mark one as read
PATCH  /api/v1/notifications/read-all        — mark all as read
DELETE /api/v1/notifications/{id}            — delete one notification
"""
import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.notification import Notification
from app.models.user import User

router = APIRouter()


# ── helpers ──────────────────────────────────────────────────────────────────

def _serialize(n: Notification) -> dict:
    return {
        "id": n.id,
        "user_id": n.user_id,
        "title": n.title,
        "message": n.message,
        "type": n.notification_type,
        "is_read": n.is_read,
        "created_at": n.created_at.isoformat() if n.created_at else None,
    }


# ── GET /notifications/ ───────────────────────────────────────────────────────

@router.get("/")
async def get_notifications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Return all notifications for the authenticated user, newest first."""
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .order_by(desc(Notification.created_at))
    )
    notifications = result.scalars().all()
    unread_count = sum(1 for n in notifications if not n.is_read)
    return {
        "notifications": [_serialize(n) for n in notifications],
        "unread_count": unread_count,
    }


# ── PATCH /notifications/read-all ─────────────────────────────────────────────
# NOTE: This route must be registered BEFORE /{id}/read so FastAPI doesn't
# treat "read-all" as the {id} parameter.

@router.patch("/read-all")
async def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Mark every unread notification for this user as read."""
    await db.execute(
        update(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,  # noqa: E712
        )
        .values(is_read=True)
    )
    await db.commit()
    return {"success": True, "message": "All notifications marked as read."}


# ── PATCH /notifications/{id}/read ────────────────────────────────────────────

@router.patch("/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Mark a single notification as read."""
    notification = await db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
    )
    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )
    notification.is_read = True
    await db.commit()
    return _serialize(notification)


# ── DELETE /notifications/{id} ────────────────────────────────────────────────

@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    """Delete a single notification.  Only the owner may delete it."""
    notification = await db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
    )
    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )
    await db.delete(notification)
    await db.commit()
