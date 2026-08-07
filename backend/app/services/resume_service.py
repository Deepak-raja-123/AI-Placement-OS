# app/services/resume_service.py
class ResumeService:
    @staticmethod
    def analyze_resume_file(filename: str):
        return {
            "ats_score": 92,
            "keyword_match_percentage": 88,
            "matched_keywords": ["FastAPI", "React", "PostgreSQL", "Docker", "Algorithms"],
            "missing_keywords": ["Kubernetes", "Redis Caching"],
            "ai_suggestions": [
                "Quantify achievements in project sections (e.g., 'Reduced latency by 45%').",
                "Ensure GitHub links are hyperlinked cleanly."
            ]
        }

resume_service = ResumeService()