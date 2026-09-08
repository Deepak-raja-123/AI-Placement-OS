from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[dict]] = Field(default_factory=list)
    context_history: Optional[List[dict]] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def normalize_history(cls, values):
        if not isinstance(values, dict):
            return values

        history = values.get("conversation_history")
        if history is None:
            history = values.get("context_history")

        if history is not None:
            values["conversation_history"] = history

        return values


class ChatResponse(BaseModel):
    sender: str = "ai"
    reply: str
    suggested_actions: List[str] = Field(default_factory=list)