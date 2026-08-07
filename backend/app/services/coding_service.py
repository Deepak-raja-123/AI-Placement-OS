# app/services/coding_service.py
class CodingService:
    @staticmethod
    def run_code(language: str, code: str):
        return {
            "status": "Accepted",
            "runtime_ms": 38.5,
            "memory_mb": 14.1,
            "test_cases_passed": 10,
            "total_test_cases": 10,
            "stdout": "All test cases passed successfully."
        }

    @staticmethod
    def review_code(code: str, language: str):
        return {
            "score": 88,
            "time_complexity": "O(N)",
            "space_complexity": "O(1)",
            "suggestions": [
                "Good use of HashMap for fast lookups.",
                "Consider handling null/empty array boundary conditions."
            ],
            "refactored_code": None
        }

coding_service = CodingService()