# app/utils/enums.py
from enum import Enum

class AcademicYear(str, Enum):
    FIRST_YEAR = "First Year"
    SECOND_YEAR = "Second Year"
    THIRD_YEAR = "Third Year"
    FINAL_YEAR = "Final Year"

class SkillLevel(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"

class InterviewType(str, Enum):
    HR = "HR"
    TECHNICAL = "Technical"
    BEHAVIORAL = "Behavioral"
    MANAGERIAL = "Managerial"

class JobType(str, Enum):
    INTERNSHIP = "Internship"
    FULL_TIME = "Full-Time"
    OFF_CAMPUS = "Off-Campus Drive"

class ApplicationStatus(str, Enum):
    APPLIED = "Applied"
    INTERVIEWING = "Interviewing"
    OFFERED = "Offered"
    REJECTED = "Rejected"

class UserRole(str, Enum):
    STUDENT = "student"
    ADMIN = "admin"