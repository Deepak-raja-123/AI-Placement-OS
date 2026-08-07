# schemas/roadmap.py
from pydantic import BaseModel
from typing import List, Optional

class RoadmapTopic(BaseModel):
    id: str
    title: str
    completed: bool = False

class RoadmapMilestone(BaseModel):
    id: str
    title: str
    status: str # 'completed', 'in_progress', 'upcoming'
    topics: List[RoadmapTopic]

class RoadmapResponse(BaseModel):
    academic_year: str
    target_company: str
    milestones: List[RoadmapMilestone]

class ToggleTopicRequest(BaseModel):
    topic_id: str
    completed: bool