# app/services/communication_service.py
class CommunicationService:
    @staticmethod
    def analyze_speech(transcript: str):
        return {
            "words_per_minute": 138,
            "clarity_rating": "Excellent",
            "grammar_score": 90,
            "confidence_score": 84,
            "filler_words_detected": ["um"],
            "ai_feedback": "Great delivery speed! Maintain your confidence level in live HR rounds."
        }

communication_service = CommunicationService()