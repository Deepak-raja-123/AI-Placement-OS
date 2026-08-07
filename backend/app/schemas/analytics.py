# schemas/analytics.py
from pydantic import BaseModel
from typing import List, Dict, Any


class AnalyticsResponse(BaseModel):
    weekly_hours_spent: List[float]
    coding_problems_solved: Dict[str, int]
    readiness_trend: List[Dict[str, Any]]
