# app/services/notification_service.py
from datetime import datetime

class NotificationService:
    @staticmethod
    def get_user_notifications(user_id: str):
        return {
            "notifications": [
                {
                    "id": "n1",
                    "title": "Streak Unlocked 🔥",
                    "message": "14 Days Streak Achieved! You earned +100 XP.",
                    "notification_type": "Streak",
                    "is_read": False,
                    "created_at": datetime.utcnow().isoformat()
                }
            ]
        }

notification_service = NotificationService()