# app/services/job_service.py
class JobService:
    @staticmethod
    def get_matched_jobs():
        return {
            "jobs": [
                {
                    "id": "job_1",
                    "title": "Member of Technical Staff (MTS)",
                    "company_name": "Zoho",
                    "job_type": "Full-Time",
                    "location": "Chennai",
                    "package_offered": "12 - 15 LPA",
                    "match_percentage": 92,
                    "apply_link": "https://careers.zoho.com"
                }
            ]
        }

job_service = JobService()