# app/models/company.py
import datetime
import uuid
from sqlalchemy import String, Text, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class CompanyPrep(Base):
    __tablename__ = "company_preps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    eligibility_criteria: Mapped[str] = mapped_column(Text, nullable=False)
    selection_process: Mapped[list] = mapped_column(JSON, default=list) # Array of rounds
    coding_pattern: Mapped[str] = mapped_column(Text, nullable=True)
    important_topics: Mapped[list] = mapped_column(JSON, default=list)
    previous_questions: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)