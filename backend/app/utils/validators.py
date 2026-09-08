# app/utils/validators.py
import re
from app.core.exceptions import AppException

def validate_cgpa(cgpa: float) -> bool:
    if not (0.0 <= cgpa <= 10.0):
        raise AppException("CGPA must be between 0.0 and 10.0")
    return True

def validate_github_url(url: str) -> bool:
    if url and not re.match(r"^https?://(www\.)?github\.com/[a-zA-Z0-9_-]+/?$", url):
        raise AppException("Invalid GitHub URL format")
    return True