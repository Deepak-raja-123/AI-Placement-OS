# app/services/interview_service.py
class InterviewService:
    @staticmethod
    def start_mock_interview(interview_type: str, company: str):
        return {
            "session_id": "int_90812",
            "interview_type": interview_type,
            "target_company": company,
            "first_question": {
                "id": "q1",
                "question": f"Walk me through your most complex project and how it aligns with {company}'s tech stack."
            }
        }

    @staticmethod
    def evaluate_answer(session_id: str, user_answer: str):
        return {
            "evaluation": {
                "grammar_score": 86,
                "confidence_score": 80,
                "technical_accuracy": 90,
                "overall_score": 85,
                "ai_feedback": "Strong answer structure. Keep your explanation concise during technical deep dives.",
                "strengths": ["Clear STAR structure", "Good domain vocabulary"],
                "weaknesses": ["Occasional filler words ('um')"],
                "next_question": {
                    "id": "q2",
                    "question": "How do you handle technical debt under tight deadlines?"
                }
            }
        }

interview_service = InterviewService()