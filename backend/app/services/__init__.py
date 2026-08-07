# app/services/__init__.py
from app.services.auth_service import auth_service
from app.services.user_service import user_service
from app.services.dashboard_service import dashboard_service
from app.services.roadmap_service import roadmap_service
from app.services.mentor_service import mentor_service
from app.services.company_service import company_service
from app.services.interview_service import interview_service
from app.services.coding_service import coding_service
from app.services.resume_service import resume_service
from app.services.aptitude_service import aptitude_service
from app.services.communication_service import communication_service
from app.services.job_service import job_service
from app.services.community_service import community_service
from app.services.analytics_service import analytics_service
from app.services.notification_service import notification_service

__all__ = [
    "auth_service",
    "user_service",
    "dashboard_service",
    "roadmap_service",
    "mentor_service",
    "company_service",
    "interview_service",
    "coding_service",
    "resume_service",
    "aptitude_service",
    "communication_service",
    "job_service",
    "community_service",
    "analytics_service",
    "notification_service",
]