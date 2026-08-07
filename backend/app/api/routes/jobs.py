# app/api/routes/jobs.py
from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/")
async def get_job_listings(current_user: User = Depends(get_current_user)):
    return {
        "jobs": [
            {
                "id": "job_1",
                "title": "Software Development Engineer Intern",
                "company": "Zoho",
                "location": "Chennai / Remote",
                "stipend": "₹35,000 / month",
                "match_percentage": 91,
            },
            {
                "id": "job_2",
                "title": "Graduate Trainee Engineer",
                "company": "TCS Digital",
                "location": "Pan India",
                "package": "₹7.0 LPA",
                "match_percentage": 85,
            },
        ]
    }
