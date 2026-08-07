# app/services/mentor_service.py
class MentorService:
    @staticmethod
    def generate_ai_response(user_id: str, query: str):
        reply = (
            f"As your Placement Coach, regarding '{query}': Focus today on 2 Medium String/Matrix questions "
            f"and complete 1 Voice AI Mock session to boost your communication score."
        )
        return {
            "sender": "ai",
            "reply": reply,
            "suggested_actions": [
                "Solve Zoho Matrix Problem",
                "Practice Voice AI Speech",
                "Review System Design Notes"
            ]
        }

mentor_service = MentorService()