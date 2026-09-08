from types import SimpleNamespace

from app.services.job_match_service import calculate_match


def test_match_is_deterministic_and_reports_skill_gaps():
    profile = SimpleNamespace(
        programming_languages=["Python"],
        technologies=["SQL", "Pandas"],
        known_skills=[],
        degree="Computer Science",
    )
    job = {
        "title": "Python Data Scientist",
        "description": "Use Python, SQL, Pandas, AWS and machine learning.",
    }

    first = calculate_match(profile, None, job)
    second = calculate_match(profile, None, job)

    assert first == second
    assert first["match_score"] == 40
    assert "Python" in first["matched_skills"]
    assert "Aws" in first["missing_skills"]