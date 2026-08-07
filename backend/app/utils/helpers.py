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

def calculate_company_readiness(user_skills: Dict[str, int], company_weights: Dict[str, float]) -> int:
    """Calculates readiness percentage specifically for a target company."""
    total = sum(user_skills.get(skill, 50) * weight for skill, weight in company_weights.items())
    return int(round(total))