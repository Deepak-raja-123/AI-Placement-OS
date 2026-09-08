# schemas/dashboard.py
from pydantic import BaseModel
from typing import List, Dict

class TaskItem(BaseModel):
    id: str
    title: str
    category: str
    duration_minutes: int
    completed: bool
    xp_reward: int

class DashboardSummaryResponse(BaseModel):
    user_name: str
    dream_company: str
    dream_package: str
    streak_days: int
    xp: int
    coins: int
    overall_readiness: int
    breakdown: Dict[str, int]
    today_tasks: List[TaskItem]