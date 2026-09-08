# backend/app/models/__init__.py

from app.core.database import Base

# ============================================================
# User
# ============================================================

from app.models.user import User

# ============================================================
# Student Profile
# ============================================================

from app.models.profile import StudentProfile

# ============================================================
# Achievements
# ============================================================

from app.models.achievement import Achievement, UserAchievement

# ============================================================
# Badges
# ============================================================

from app.models.badge import Badge, UserBadge

# ============================================================
# Roadmap
# ============================================================

from app.models.roadmap import Roadmap, UserRoadmapProgress

# ============================================================
# Coding
# ============================================================

from app.models.coding import CodingQuestion, UserSubmission, CodingSubmission, UserCodingProgress, CodingDraft

# ============================================================
# Aptitude
# ============================================================

from app.models.aptitude import AptitudeQuestion, AptitudeAttempt, UserAptitudeQuiz

# ============================================================
# Communication
# ============================================================

from app.models.communication import SpeechPracticeSession

# ============================================================
# Interview
# ============================================================

from app.models.interview import MockInterviewSession

# ============================================================
# Jobs
# ============================================================

from app.models.job import JobPosting, JobApplication, SavedJob

# ============================================================
# Notifications
# ============================================================

from app.models.notification import Notification

# ============================================================
# Company Preparation
# ============================================================

from app.models.company import CompanyPrep

# ============================================================
# Resume
# IMPORTANT:
# ResumeAnalysis already exists in resume.py
# ============================================================

from app.models.resume import ResumeAnalysis

# ============================================================
# Community
# ============================================================

from app.models.community import CommunityPost, PostComment

# ============================================================
# Analytics
# ============================================================

from app.models.analytics import UserAnalyticsLog

# ============================================================
# Games
# ============================================================

from app.models.game import GameDailyCompletion, GameQuizSession, GameResult

# ============================================================
# Connections game
# ============================================================

from app.models.connections import ConnectionsDailyCompletion

# ============================================================
# User Settings
# ============================================================

from app.models.user_settings import UserSettings


# ============================================================
# Public exports
# ============================================================

__all__ = [
    "Base",

    # User
    "User",

    # Profile
    "StudentProfile",

    # Achievements
    "Achievement",
    "UserAchievement",

    # Badges
    "Badge",
    "UserBadge",

    # Roadmap
    "Roadmap",
    "UserRoadmapProgress",

    # Coding
    "CodingQuestion",
    "UserSubmission",
    "CodingSubmission",
    "UserCodingProgress",
    "CodingDraft",

    # Aptitude
    "AptitudeQuestion",
    "AptitudeAttempt",
    "UserAptitudeQuiz",

    # Communication
    "SpeechPracticeSession",

    # Interview
    "MockInterviewSession",

    # Jobs
    "JobPosting",
    "JobApplication",
    "SavedJob",

    # Notifications
    "Notification",

    # Company
    "CompanyPrep",

    # Resume
    "ResumeAnalysis",

    # Community
    "CommunityPost",
    "PostComment",

    # Analytics
    "UserAnalyticsLog",
    "GameResult",
    "GameDailyCompletion",
    "GameQuizSession",
    # Connections
    "ConnectionsDailyCompletion",
    # User Settings
    "UserSettings",
]