# app/services/aptitude_service.py
class AptitudeService:
    @staticmethod
    def get_daily_quiz():
        return {
            "quiz_id": "quiz_881",
            "questions": [
                {
                    "id": "q1",
                    "category": "Quantitative",
                    "question_text": "A man buys an item for $100 and sells it for $120. Profit percentage?",
                    "options": ["15%", "20%", "25%", "30%"]
                }
            ]
        }

aptitude_service = AptitudeService()