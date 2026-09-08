# schemas/community.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class PostCreateRequest(BaseModel):
    title: str
    content: str
    tags: List[str] = []

class PostResponse(BaseModel):
    id: str
    author_name: str
    title: str
    content: str
    tags: List[str]
    upvotes: int
    created_at: datetime