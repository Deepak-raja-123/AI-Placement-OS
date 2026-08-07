# schemas/aptitude.py
from pydantic import BaseModel
from typing import List

class AptitudeQuestionSchema(BaseModel):
    id: str
    category: str
    question_text: str
    options: List[str]

class AptitudeQuizResponse(BaseModel):
    quiz_id: str
    questions: List[AptitudeQuestionSchema]