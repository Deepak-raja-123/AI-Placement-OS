# app/schemas/user.py
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    xp: int
    coins: int
    streak_days: int
    created_at: datetime

    model_config = {"from_attributes": True}
