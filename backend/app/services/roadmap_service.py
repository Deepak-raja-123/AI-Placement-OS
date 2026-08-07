# app/services/roadmap_service.py
class RoadmapService:
    @staticmethod
    def generate_roadmap(academic_year: str, dream_company: str):
        roadmaps_by_year = {
            "First Year": [
                {"id": "m1", "title": "Programming & Web Fundamentals", "status": "in_progress", "topics": [{"id": "t1", "title": "Python & C Basics", "completed": True}, {"id": "t2", "title": "Git & GitHub Workflow", "completed": False}]},
                {"id": "m2", "title": "Aptitude & Hackathons", "status": "upcoming", "topics": [{"id": "t3", "title": "Basic Quant Tricks", "completed": False}]}
            ],
            "Third Year": [
                {"id": "m1", "title": "Advanced Data Structures & Algorithms", "status": "completed", "topics": [{"id": "t1", "title": "Trees & Graphs", "completed": True}, {"id": "t2", "title": "Dynamic Programming", "completed": True}]},
                {"id": "m2", "title": "System Design & Full-Stack Projects", "status": "in_progress", "topics": [{"id": "t3", "title": "FastAPI & PostgreSQL", "completed": True}, {"id": "t4", "title": "Redis Caching", "completed": False}]},
                {"id": "m3", "title": "AI Mock Interviews", "status": "upcoming", "topics": [{"id": "t5", "title": "STAR Method Practice", "completed": False}]}
            ]
        }
        return {
            "academic_year": academic_year,
            "target_company": dream_company,
            "milestones": roadmaps_by_year.get(academic_year, roadmaps_by_year["Third Year"])
        }

roadmap_service = RoadmapService()