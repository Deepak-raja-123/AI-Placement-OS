from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str
    context_history: Optional[List[dict]] = []

class ChatResponse(BaseModel):
    sender: str = "ai"
    reply: str
    suggested_actions: List[str] = []