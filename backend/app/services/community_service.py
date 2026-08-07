# app/services/community_service.py
from datetime import datetime

class CommunityService:
    @staticmethod
    def get_feed():
        return {
            "posts": [
                {
                    "id": "post_1",
                    "author_name": "Rohan Mehta",
                    "title": "Cleared Zoho Advanced Coding Round - My Tips!",
                    "content": "Focus heavily on Matrix transposition and string parsing in C...",
                    "tags": ["Zoho", "InterviewExperience", "C"],
                    "upvotes": 58,
                    "created_at": datetime.utcnow().isoformat()
                }
            ]
        }

community_service = CommunityService()