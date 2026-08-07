# app/services/analytics_service.py
class AnalyticsService:
    @staticmethod
    def get_user_analytics(user_id: str):
        return {
            "weekly_hours_spent": [3.5, 4.0, 2.5, 5.0, 4.2, 3.8, 4.5],
            "coding_problems_solved": {"easy": 45, "medium": 32, "hard": 8},
            "readiness_trend": [
                {"date": "2026-07-01", "score": 58},
                {"date": "2026-07-15", "score": 64},
                {"date": "2026-08-01", "score": 74}
            ]
        }

analytics_service = AnalyticsService()