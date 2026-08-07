# app/models/__init__.py
from app.core.database import Base
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.achievement import Achievement, UserAchievement
from app.models.badge import Badge, UserBadge
from app.models.roadmap import Roadmap, UserRoadmapProgress
from app.models.coding import CodingQuestion, UserSubmission
from app.models.aptitude import AptitudeQuestion, UserAptitudeQuiz
from app.models.communication import SpeechPracticeSession
from app.models.interview import MockInterviewSession
from app.models.job import JobPosting, JobApplication
from app.models.notification import Notification
from app.models.company import CompanyPrep
from app.models.resume import ResumeAnalysis
from app.models.community import CommunityPost, PostComment
from app.models.analytics import UserAnalyticsLog

__all__ = [
    "Base",
    "User",
    "StudentProfile",
    "Achievement",
    "UserAchievement",
    "Badge",
    "UserBadge",
    "Roadmap",
    "UserRoadmapProgress",
    "CodingQuestion",
    "UserSubmission",
    "AptitudeQuestion",
    "UserAptitudeQuiz",
    "SpeechPracticeSession",
    "MockInterviewSession",
    "JobPosting",
    "JobApplication",
    "Notification",
    "CompanyPrep",
    "ResumeAnalysis",
    "CommunityPost",
    "PostComment",
    "UserAnalyticsLog",
]