from typing import Dict, Any

def calculate_overall_readiness(breakdown: Dict[str, int]) -> int:
    """Calculates weighted overall placement readiness score (0-100%)."""
    weights = {
        "coding": 0.25,
        "technical": 0.20,
        "projects": 0.15,
        "communication": 0.15,
        "aptitude": 0.10,
        "resume": 0.05,
        "github": 0.05,
        "linkedin": 0.05,
    }
    
    total_score = sum(breakdown.get(key, 50) * weight for key, weight in weights.items())
    return int(round(total_score))


def build_profile_readiness_breakdown(data: Any) -> Dict[str, int]:
    return {
        "coding": 80 if data.coding_level == "Advanced" else (65 if data.coding_level == "Intermediate" else 45),
        "communication": 85 if data.english_level == "Advanced" else (60 if data.english_level == "Intermediate" else 40),
        "resume": 90,
        "technical": 75,
        "projects": 70,
        "github": 70 if data.github_url else 40,
        "linkedin": 80 if data.linkedin_url else 40,
        "aptitude": 75 if data.aptitude_level == "Advanced" else (60 if data.aptitude_level == "Intermediate" else 45),
    }

def calculate_company_readiness(user_skills: Dict[str, int], company_weights: Dict[str, float]) -> int:
    """Calculates readiness percentage specifically for a target company."""
    total = sum(user_skills.get(skill, 50) * weight for skill, weight in company_weights.items())
    return int(round(total))