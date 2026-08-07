# app/services/dashboard_service.py
class DashboardService:
    @staticmethod
    def get_user_dashboard(user_id: str):
        return {
            "user_name": "Alex Vance",
            "dream_company": "Zoho",
            "dream_package": "15 LPA",
            "streak_days": 14,
            "xp": 3450,
            "coins": 480,
            "overall_readiness": 74,
            "breakdown": {
                "coding": 80,
                "communication": 61,
                "resume": 92,
                "technical": 70,
                "projects": 75,
                "github": 68,
                "linkedin": 83,
                "aptitude": 65
            },
            "today_tasks": [
                {"id": "1", "title": "Solve 2 LeetCode Medium Problems", "category": "Coding", "duration_minutes": 45, "completed": False, "xp_reward": 50},
                {"id": "2", "title": "Quantitative Aptitude Daily Quiz", "category": "Aptitude", "duration_minutes": 20, "completed": True, "xp_reward": 30},
                {"id": "3", "title": "Record AI Voice Mock Response", "category": "Communication", "duration_minutes": 15, "completed": False, "xp_reward": 40}
            ]
        }

dashboard_service = DashboardService()