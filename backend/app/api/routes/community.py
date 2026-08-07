# app/api/routes/community.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


class PostCreateRequest(BaseModel):
    title: str
    content: str
    tags: List[str]


@router.get("/feed")
async def get_community_feed(current_user: User = Depends(get_current_user)):
    return {
        "posts": [
            {
                "id": "post_1",
                "author": "Priya Sharma",
                "title": "My Zoho Technical Round Experience 2026",
                "upvotes": 42,
                "comments_count": 12,
            }
        ]
    }


@router.post("/post")
async def create_community_post(
    data: PostCreateRequest, current_user: User = Depends(get_current_user)
):
    return {"message": "Post created successfully", "post_id": "post_102"}
