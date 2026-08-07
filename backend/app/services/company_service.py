class CompanyService:
    @staticmethod
    def get_company_prep_plan(company_name: str):
        return {
            "company_name": company_name,
            "eligibility_criteria": "60% in 10th, 12th, and Degree without active backlogs.",
            "selection_process": ["Round 1: Online Aptitude", "Round 2: Advanced Coding", "Round 3: Tech Interview", "Round 4: HR Interview"],
            "coding_pattern": "Arrays, Pointers, Matrix Transpose, Recursion",
            "important_topics": ["C/C++", "Data Structures", "SQL Queries", "OOPs Concepts"],
            "readiness_score": 76,
            "readiness_breakdown": {"coding": 82, "sql": 91, "communication": 63, "projects": 74, "problem_solving": 70},
            "ai_improvement_plan": [
                "Dedicate 3 days to C pointers and Matrix manipulation.",
                "Conduct 2 Voice HR Mock Interviews to improve clarity score."
            ]
        }

company_service = CompanyService()