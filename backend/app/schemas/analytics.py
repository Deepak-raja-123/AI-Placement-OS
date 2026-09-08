# schemas/analytics.py
from pydantic import BaseModel, Field


class StudyHoursPoint(BaseModel):
    day: str
    hours: float


class CodingProblems(BaseModel):
    easy: int = 0
    medium: int = 0
    hard: int = 0
    total: int = 0


class ReadinessHistoryPoint(BaseModel):
    date: str
    score: int


class AnalyticsSummary(BaseModel):
    total_study_hours: float = 0
    total_problems_solved: int = 0
    current_readiness_score: int = 0


class AnalyticsResponse(BaseModel):
    weekly_study_hours: list[StudyHoursPoint] = Field(default_factory=list)
    coding_problems: CodingProblems = Field(default_factory=CodingProblems)
    readiness_history: list[ReadinessHistoryPoint] = Field(default_factory=list)
    summary: AnalyticsSummary = Field(default_factory=AnalyticsSummary)
