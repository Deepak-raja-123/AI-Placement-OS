# app/utils/constants.py

DEFAULT_XP_REWARDS = {
    "DAILY_LOGIN": 10,
    "TASK_COMPLETED": 25,
    "CODING_QUESTION_EASY": 30,
    "CODING_QUESTION_MEDIUM": 50,
    "CODING_QUESTION_HARD": 100,
    "MOCK_INTERVIEW_COMPLETED": 150,
    "APTITUDE_QUIZ_COMPLETED": 35,
}

SUPPORTED_COMPANIES = [
    "TCS", "Infosys", "Wipro", "Cognizant", "Accenture", 
    "Zoho", "Capgemini", "Deloitte", "Amazon", "Microsoft", 
    "Google", "Meta", "Oracle", "Adobe", "Cisco"
]

DEFAULT_READINESS_BREAKDOWN = {
    "coding": 50,
    "communication": 50,
    "resume": 50,
    "technical": 50,
    "projects": 50,
    "github": 50,
    "linkedin": 50,
    "aptitude": 50
}