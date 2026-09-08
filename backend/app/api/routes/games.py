import datetime
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.game import GameDailyCompletion, GameQuizSession, GameResult
from app.models.user import User

router = APIRouter(prefix="/games", tags=["Games"])

GAME_CATALOG = [
    {"id": "code-recall", "title": "Code Recall", "description": "Spot the output before the clock runs out.", "skill": "Logic", "max_score": 5, "xp_cap": 25},
    {"id": "aptitude-blitz", "title": "Aptitude Blitz", "description": "Clear five placement-style questions at speed.", "skill": "Aptitude", "max_score": 5, "xp_cap": 30},
    {"id": "interview-sprint", "title": "Interview Sprint", "description": "Choose the strongest answer in each interview moment.", "skill": "Communication", "max_score": 5, "xp_cap": 30},
    {"id": "connections", "title": "Connection Challenge", "description": "Choose the people who can move your career forward.", "skill": "Networking", "max_score": 100, "xp_cap": 75},
]
GAME_IDS = {game["id"] for game in GAME_CATALOG}
QUIZ_QUESTIONS = {
    "code-recall": [
        {"prompt": "What does a stack follow?", "options": ["FIFO", "LIFO", "Random access", "Priority order"], "answer": "LIFO"},
        {"prompt": "Which structure gives average O(1) key lookup?", "options": ["Array", "Linked list", "Hash map", "Binary tree"], "answer": "Hash map"},
        {"prompt": "What does a base case prevent in recursion?", "options": ["Sorting", "Infinite calls", "Memory allocation", "Compilation"], "answer": "Infinite calls"},
        {"prompt": "Which value represents an empty pointer in C?", "options": ["void", "NULL", "empty", "None"], "answer": "NULL"},
        {"prompt": "Binary search requires data to be...", "options": ["Hashed", "Random", "Sorted", "Duplicated"], "answer": "Sorted"},
    ],
    "aptitude-blitz": [
        {"prompt": "25% of 240 is...", "options": ["40", "50", "60", "80"], "answer": "60"},
        {"prompt": "If 3 pens cost 45, 7 pens cost...", "options": ["90", "95", "105", "120"], "answer": "105"},
        {"prompt": "The next prime after 17 is...", "options": ["18", "19", "21", "23"], "answer": "19"},
        {"prompt": "A train covers 120 km in 2 hours. Its speed is...", "options": ["40 km/h", "50 km/h", "60 km/h", "80 km/h"], "answer": "60 km/h"},
        {"prompt": "The average of 8 and 14 is...", "options": ["10", "11", "12", "22"], "answer": "11"},
    ],
    "interview-sprint": [
        {"prompt": "When you do not know an answer, you should...", "options": ["Guess confidently", "Stay silent", "Explain your approach and be honest", "Change the topic"], "answer": "Explain your approach and be honest"},
        {"prompt": "A strong STAR answer starts with...", "options": ["The result", "The situation", "A question", "A joke"], "answer": "The situation"},
        {"prompt": "The best response to feedback is to...", "options": ["Defend every choice", "Thank them and describe an action", "Ignore it", "Blame the deadline"], "answer": "Thank them and describe an action"},
        {"prompt": "For a team disagreement, first...", "options": ["Escalate immediately", "Listen and align on the goal", "Pick the loudest view", "Stop contributing"], "answer": "Listen and align on the goal"},
        {"prompt": "A concise introduction should mention...", "options": ["Your whole biography", "Role-relevant strengths and evidence", "Only your marks", "Your salary expectation"], "answer": "Role-relevant strengths and evidence"},
    ],
}


class GameResultCreate(BaseModel):
    game_type: str
    score: int = Field(ge=0)
    max_score: int = Field(gt=0)
    duration_ms: int = Field(ge=0, le=3600000)
    attempt_id: str = Field(min_length=8, max_length=64)


class QuizAnswer(BaseModel):
    question_index: int = Field(ge=0)
    answer: str = Field(min_length=1, max_length=255)


class DailyCompletion(BaseModel):
    score: int = Field(ge=0, le=5)


@router.get("")
async def get_games(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    history_result = await db.execute(
        select(GameResult).where(GameResult.user_id == current_user.id).order_by(desc(GameResult.played_at)).limit(10)
    )
    history = history_result.scalars().all()
    total_played = await db.scalar(select(func.count(GameResult.id)).where(GameResult.user_id == current_user.id)) or 0
    best_score = await db.scalar(select(func.max(GameResult.score)).where(GameResult.user_id == current_user.id, GameResult.game_type != "connections")) or 0
    return {
        "games": GAME_CATALOG,
        "stats": {"total_played": total_played, "best_score": best_score, "xp": current_user.xp},
        "history": [
            {"id": item.id, "game_type": item.game_type, "score": item.score, "max_score": item.max_score, "xp_earned": item.xp_earned, "duration_ms": item.duration_ms, "played_at": item.played_at}
            for item in history
        ],
    }


@router.get("/daily")
async def get_daily_challenge(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    today = datetime.date.today()
    completion = await db.scalar(select(GameDailyCompletion).where(GameDailyCompletion.user_id == current_user.id, GameDailyCompletion.challenge_date == today))
    return {"challenge_date": today, "title": "Daily Placement Sprint", "description": "Complete one focused five-question round.", "max_score": 5, "xp_cap": 40, "completed": completion is not None, "result": None if completion is None else {"score": completion.score, "xp_earned": completion.xp_earned}}


@router.post("/daily/complete")
async def complete_daily_challenge(
    data: DailyCompletion,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    today = datetime.date.today()
    existing = await db.scalar(select(GameDailyCompletion).where(GameDailyCompletion.user_id == current_user.id, GameDailyCompletion.challenge_date == today))
    if existing is not None:
        return {"completed": True, "duplicate": True, "score": existing.score, "xp_earned": 0, "total_xp": current_user.xp}
    xp_earned = round((data.score / 5) * 40)
    completion = GameDailyCompletion(user_id=current_user.id, challenge_date=today, score=data.score, xp_earned=xp_earned)
    db.add(completion)
    current_user.xp += xp_earned
    await db.commit()
    return {"completed": True, "duplicate": False, "score": data.score, "xp_earned": xp_earned, "total_xp": current_user.xp}


@router.post("/quiz/start")
async def start_quiz(
    game_type: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    if game_type not in GAME_IDS:
        raise HTTPException(status_code=400, detail="Unknown game.")
    questions = QUIZ_QUESTIONS[game_type]
    session = GameQuizSession(user_id=current_user.id, game_type=game_type, questions=questions)
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return {"quiz_id": session.id, "game_type": session.game_type, "questions": [{key: value for key, value in question.items() if key != "answer"} for question in session.questions]}


@router.post("/quiz/{quiz_id}/submit")
async def submit_quiz(
    quiz_id: str,
    data: QuizAnswer,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    session = await db.scalar(select(GameQuizSession).where(GameQuizSession.id == quiz_id, GameQuizSession.user_id == current_user.id))
    if session is None:
        raise HTTPException(status_code=404, detail="Quiz not found.")
    if session.completed:
        return {"completed": True, "duplicate": True, "score": session.score}
    if data.question_index >= len(session.questions):
        raise HTTPException(status_code=400, detail="Invalid question index.")
    session.score += 1 if data.answer.strip() == session.questions[data.question_index]["answer"] else 0
    if data.question_index == len(session.questions) - 1:
        session.completed = True
        session.completed_at = datetime.datetime.utcnow()
    await db.commit()
    next_question = None if session.completed else session.questions[data.question_index + 1]
    if next_question is not None:
        next_question = {key: value for key, value in next_question.items() if key != "answer"}
    return {"completed": session.completed, "duplicate": False, "score": session.score, "next_question": next_question}


@router.get("/history")
async def get_game_history(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(GameResult).where(GameResult.user_id == current_user.id).order_by(desc(GameResult.played_at)))
    return [{"id": item.id, "game_type": item.game_type, "score": item.score, "max_score": item.max_score, "xp_earned": item.xp_earned, "duration_ms": item.duration_ms, "played_at": item.played_at} for item in result.scalars().all()]


@router.get("/leaderboard")
async def get_leaderboard(db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(User.full_name, func.sum(GameResult.score).label("score"), func.count(GameResult.id).label("rounds")).join(GameResult, GameResult.user_id == User.id).group_by(User.id).order_by(desc("score")).limit(20))
    return [{"rank": rank, "user": name, "score": score or 0, "xp": 0, "rounds": rounds} for rank, (name, score, rounds) in enumerate(result.all(), start=1)]


@router.get("/achievements")
async def get_game_achievements(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_async_db)):
    rounds = await db.scalar(select(func.count(GameResult.id)).where(GameResult.user_id == current_user.id)) or 0
    best = await db.scalar(select(func.max(GameResult.score)).where(GameResult.user_id == current_user.id)) or 0
    return [{"id": "first-round", "title": "First Round", "unlocked": rounds >= 1}, {"id": "perfect-round", "title": "Perfect Round", "unlocked": best >= 5}, {"id": "ten-rounds", "title": "Ten Rounds", "unlocked": rounds >= 10}]


@router.get("/statistics")
async def get_game_statistics(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_async_db)):
    rounds = await db.scalar(select(func.count(GameResult.id)).where(GameResult.user_id == current_user.id)) or 0
    total_score = await db.scalar(select(func.sum(GameResult.score)).where(GameResult.user_id == current_user.id)) or 0
    return {"rounds_played": rounds, "total_score": total_score, "average_score": round(total_score / rounds, 2) if rounds else 0, "xp": current_user.xp}


@router.post("/results")
async def submit_game_result(
    data: GameResultCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    game = next((item for item in GAME_CATALOG if item["id"] == data.game_type), None)
    if game is None or data.max_score != game["max_score"]:
        raise HTTPException(status_code=400, detail="Unknown game or invalid score range.")
    if data.score > data.max_score:
        raise HTTPException(status_code=400, detail="Score cannot exceed the maximum score.")

    xp_earned = round((data.score / data.max_score) * game["xp_cap"])
    result = GameResult(
        user_id=current_user.id,
        game_type=data.game_type,
        score=data.score,
        max_score=data.max_score,
        xp_earned=xp_earned,
        duration_ms=data.duration_ms,
        attempt_id=data.attempt_id,
        played_at=datetime.datetime.utcnow(),
    )
    db.add(result)
    current_user.xp += xp_earned
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        existing = await db.scalar(select(GameResult).where(GameResult.user_id == current_user.id, GameResult.attempt_id == data.attempt_id))
        if existing is None:
            raise
        return {"id": existing.id, "game_type": existing.game_type, "score": existing.score, "max_score": existing.max_score, "xp_earned": 0, "total_xp": current_user.xp, "duplicate": True, "played_at": existing.played_at}
    await db.refresh(result)
    return {"id": result.id, "game_type": result.game_type, "score": result.score, "max_score": result.max_score, "xp_earned": result.xp_earned, "total_xp": current_user.xp, "duplicate": False, "played_at": result.played_at}