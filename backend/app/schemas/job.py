# schemas/job.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class JobResponse(BaseModel):
    id: str
    title: str
    company_name: str
    job_type: str
    location: str
    package_offered: str
    match_percentage: int
    apply_link: str
    deadline: Optional[datetime] = None