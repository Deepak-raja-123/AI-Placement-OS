"""Connections word-puzzle game routes.

Endpoints
---------
GET  /api/v1/games/connections/today
    Returns today's puzzle (words shuffled, categories hidden).
    If the user already completed today's puzzle the response includes
    their result so the frontend can show the "already completed" screen.

POST /api/v1/games/connections/complete
    Accepts the finished-game payload, validates it server-side, awards
    XP, and saves to both connections_daily_completions (Connections-
    specific fields) and game_results (generic row for leaderboard /
    history queries).  Idempotent: a second call returns duplicate=True
    with xp_earned=0.

GET  /api/v1/games/connections/history
    The authenticated user's full Connections history, newest first.

GET  /api/v1/games/connections/leaderboard
    Top 20 scores for today's puzzle, ranked by score desc then
    duration_seconds asc (tie-break on speed).
"""
from __future__ import annotations

import datetime
import hashlib
import math
import random
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_async_db
from app.models.connections import ConnectionsDailyCompletion
from app.models.game import GameResult
from app.models.user import User

router = APIRouter(prefix="/connections", tags=["Connections"])

# ---------------------------------------------------------------------------
# Puzzle bank — deterministic daily selection via date-seeded RNG
# ---------------------------------------------------------------------------

PUZZLE_BANK: list[dict[str, Any]] = [
    {
        "groups": [
            {"category": "Programming Languages", "color": "yellow",
             "words": ["Python", "Java", "Rust", "C++"]},
            {"category": "Fruits",                "color": "green",
             "words": ["Apple", "Mango", "Banana", "Orange"]},
            {"category": "Wild Animals",          "color": "blue",
             "words": ["Tiger", "Lion", "Bear", "Wolf"]},
            {"category": "Colors",                "color": "purple",
             "words": ["Red", "Blue", "Green", "Yellow"]},
        ],
    },
    {
        "groups": [
            {"category": "Cloud Platforms",        "color": "yellow",
             "words": ["AWS", "Azure", "GCP", "Heroku"]},
            {"category": "Database Technologies", "color": "green",
             "words": ["MySQL", "MongoDB", "Redis", "Postgres"]},
            {"category": "Data Structures",       "color": "blue",
             "words": ["Stack", "Queue", "Heap", "Trie"]},
            {"category": "Developer Tools",       "color": "purple",
             "words": ["Docker", "Git", "Webpack", "Nginx"]},
        ],
    },
    {
        "groups": [
            {"category": "AI / ML Terms",         "color": "yellow",
             "words": ["Epoch", "Gradient", "Tensor", "Dropout"]},
            {"category": "Web Technologies",      "color": "green",
             "words": ["React", "Vue", "Angular", "Svelte"]},
            {"category": "Operating Systems",     "color": "blue",
             "words": ["Linux", "macOS", "Windows", "Ubuntu"]},
            {"category": "Git Commands",          "color": "purple",
             "words": ["Commit", "Rebase", "Stash", "Cherry-pick"]},
        ],
    },
    {
        "groups": [
            {"category": "Sorting Algorithms",    "color": "yellow",
             "words": ["Quicksort", "Mergesort", "Heapsort", "Timsort"]},
            {"category": "Interview Concepts",    "color": "green",
             "words": ["STAR", "Whiteboard", "Behavioral", "System Design"]},
            {"category": "Network Layers (OSI)",  "color": "blue",
             "words": ["Physical", "Transport", "Session", "Application"]},
            {"category": "Placement Terms",       "color": "purple",
             "words": ["CTC", "Stipend", "PPO", "Bond"]},
        ],
    },
    {
        "groups": [
            {"category": "JavaScript Concepts",   "color": "yellow",
             "words": ["Closure", "Promise", "Hoisting", "Prototype"]},
            {"category": "College Subjects",      "color": "green",
             "words": ["DBMS", "OS", "CN", "TOC"]},
            {"category": "Programming Concepts",  "color": "blue",
             "words": ["Recursion", "Polymorphism", "Encapsulation", "Abstraction"]},
            {"category": "Linux Commands",        "color": "purple",
             "words": ["grep", "awk", "chmod", "curl"]},
        ],
    },
    {
        "groups": [
            {"category": "Things on a Keyboard",  "color": "yellow",
             "words": ["Shift", "Escape", "Backspace", "Caps Lock"]},
            {"category": "NoSQL Databases",       "color": "green",
             "words": ["Cassandra", "CouchDB", "DynamoDB", "Firebase"]},
            {"category": "Big-O Complexities",    "color": "blue",
             "words": ["O(1)", "O(n)", "O(n²)", "O(log n)"]},
            {"category": "API Paradigms",         "color": "purple",
             "words": ["REST", "GraphQL", "gRPC", "SOAP"]},
        ],
    },
    {
        "groups": [
            {"category": "Python Built-ins",      "color": "yellow",
             "words": ["map", "filter", "zip", "enumerate"]},
            {"category": "Design Patterns",       "color": "green",
             "words": ["Singleton", "Observer", "Factory", "Decorator"]},
            {"category": "Container Tech",        "color": "blue",
             "words": ["Docker", "Podman", "Kubernetes", "Helm"]},
            {"category": "Testing Types",         "color": "purple",
             "words": ["Unit", "Integration", "E2E", "Regression"]},
        ],
    },
    {
        "groups": [
            {"category": "HTTP Methods",          "color": "yellow",
             "words": ["GET", "POST", "PATCH", "DELETE"]},
            {"category": "Search Algorithms",     "color": "green",
             "words": ["BFS", "DFS", "A*", "Dijkstra"]},
            {"category": "ML Model Types",        "color": "blue",
             "words": ["CNN", "RNN", "GAN", "Transformer"]},
            {"category": "IDE Features",          "color": "purple",
             "words": ["Debugger", "Linter", "Formatter", "Snippets"]},
        ],
    },
    {
        "groups": [
            {"category": "CSS Units",             "color": "yellow",
             "words": ["px", "em", "rem", "vw"]},
            {"category": "State Management",      "color": "green",
             "words": ["Redux", "Zustand", "MobX", "Recoil"]},
            {"category": "Version Control Hosts", "color": "blue",
             "words": ["GitHub", "GitLab", "Bitbucket", "Gitea"]},
            {"category": "Agile Ceremonies",      "color": "purple",
             "words": ["Standup", "Retrospective", "Sprint Review", "Backlog Grooming"]},
        ],
    },
    {
        "groups": [
            {"category": "Cybersecurity Attacks", "color": "yellow",
             "words": ["XSS", "CSRF", "SQL Injection", "Buffer Overflow"]},
            {"category": "Message Brokers",       "color": "green",
             "words": ["Kafka", "RabbitMQ", "NATS", "Pulsar"]},
            {"category": "Functional Concepts",   "color": "blue",
             "words": ["Monad", "Functor", "Currying", "Immutability"]},
            {"category": "Soft Skills",           "color": "purple",
             "words": ["Empathy", "Ownership", "Communication", "Adaptability"]},
        ],
    },
]

# XP config for Connections
CONNECTIONS_XP_WIN = 50
CONNECTIONS_XP_PERFECT = 75   # 0 mistakes
CONNECTIONS_XP_LOSS = 10
CONNECTIONS_MAX_SCORE = 1000
CONNECTIONS_MAX_MISTAKES = 4


def _puzzle_for_date(date: datetime.date) -> tuple[int, dict[str, Any]]:
    """Return (puzzle_number, puzzle_dict) deterministically for *date*."""
    # Use the date string as a seed so every user gets the same puzzle.
    seed_str = date.isoformat()
    seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16)  # noqa: S324
    rng = random.Random(seed)

    # Puzzle number counted from a fixed epoch (2026-01-01 = puzzle #1).
    epoch = datetime.date(2026, 1, 1)
    puzzle_number = (date - epoch).days + 1

    puzzle = PUZZLE_BANK[seed % len(PUZZLE_BANK)]
    return puzzle_number, puzzle


def _shuffled_words(puzzle: dict[str, Any], seed: int) -> list[str]:
    """Return the 16 words in a deterministically shuffled order."""
    words = [w for group in puzzle["groups"] for w in group["words"]]
    rng = random.Random(seed + 1)
    rng.shuffle(words)
    return words


def _compute_score(mistakes: int, duration_seconds: int) -> int:
    """Server-side score calculation.

    Base 1000, subtract 100 per mistake, subtract time penalty
    (1 point per 3 seconds beyond the first 60 s), floor at 0.
    """
    base = CONNECTIONS_MAX_SCORE
    mistake_penalty = mistakes * 100
    time_penalty = max(0, math.floor((duration_seconds - 60) / 3))
    return max(0, base - mistake_penalty - time_penalty)


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class ConnectionsCompletePayload(BaseModel):
    puzzle_id: str = Field(min_length=5, max_length=64)
    mistakes: int = Field(ge=0, le=CONNECTIONS_MAX_MISTAKES)
    duration_seconds: int = Field(ge=0, le=7200)
    won: bool
    attempt_id: str = Field(min_length=8, max_length=64)

    @field_validator("puzzle_id")
    @classmethod
    def validate_puzzle_id_format(cls, value: str) -> str:
        # Must look like "connections-YYYY-MM-DD"
        if not value.startswith("connections-"):
            raise ValueError("Invalid puzzle_id format.")
        return value


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/today")
async def get_today_puzzle(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
) -> dict[str, Any]:
    """Return today's shuffled word grid.

    The response never includes category assignments for un-solved groups
    — it only exposes the shuffled word list plus the puzzle_id and
    puzzle_number.  If the user has already completed today's puzzle the
    response also contains their result.
    """
    today = datetime.date.today()
    puzzle_id = f"connections-{today.isoformat()}"
    puzzle_number, puzzle = _puzzle_for_date(today)

    # Date-seeded integer for word-shuffle.
    seed_int = int(hashlib.md5(today.isoformat().encode()).hexdigest(), 16)  # noqa: S324
    shuffled = _shuffled_words(puzzle, seed_int)

    # Check whether this user already completed today's puzzle.
    existing: ConnectionsDailyCompletion | None = await db.scalar(
        select(ConnectionsDailyCompletion).where(
            ConnectionsDailyCompletion.user_id == current_user.id,
            ConnectionsDailyCompletion.challenge_date == today,
        )
    )

    already_completed = existing is not None
    result_payload: dict[str, Any] | None = None
    if already_completed and existing is not None:
        result_payload = {
            "score": existing.score,
            "mistakes": existing.mistakes,
            "duration_seconds": existing.duration_seconds,
            "xp_earned": existing.xp_earned,
            "is_perfect": existing.is_perfect,
            "won": existing.won,
            "completed_at": existing.completed_at.isoformat(),
        }

    return {
        "puzzle_id": puzzle_id,
        "puzzle_number": puzzle_number,
        "challenge_date": today.isoformat(),
        "words": shuffled,
        "max_mistakes": CONNECTIONS_MAX_MISTAKES,
        "already_completed": already_completed,
        "result": result_payload,
    }


@router.post("/complete")
async def complete_connections(
    payload: ConnectionsCompletePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
) -> dict[str, Any]:
    """Record a completed Connections game, award XP.

    Security notes
    --------------
    * Score is computed server-side from mistakes + duration_seconds;
      we never trust a score from the frontend.
    * The puzzle_id must match today's puzzle_id (no backdating).
    * Idempotent: the unique constraint on (user_id, challenge_date)
      ensures a second submission returns duplicate=True, xp_earned=0.
    * attempt_id feeds into the generic game_results row unique
      constraint (user_id, attempt_id) providing a second layer of
      idempotency.
    """
    today = datetime.date.today()
    expected_puzzle_id = f"connections-{today.isoformat()}"

    if payload.puzzle_id != expected_puzzle_id:
        raise HTTPException(
            status_code=400,
            detail="Puzzle ID does not match today's puzzle.",
        )

    # --- Idempotency: check connections_daily_completions ---
    existing: ConnectionsDailyCompletion | None = await db.scalar(
        select(ConnectionsDailyCompletion).where(
            ConnectionsDailyCompletion.user_id == current_user.id,
            ConnectionsDailyCompletion.challenge_date == today,
        )
    )
    if existing is not None:
        return {
            "duplicate": True,
            "score": existing.score,
            "xp_earned": 0,
            "total_xp": current_user.xp,
            "is_perfect": existing.is_perfect,
            "won": existing.won,
        }

    # --- Server-side scoring ---
    score = _compute_score(payload.mistakes, payload.duration_seconds)
    is_perfect = payload.won and payload.mistakes == 0

    if payload.won:
        xp_earned = CONNECTIONS_XP_PERFECT if is_perfect else CONNECTIONS_XP_WIN
    else:
        xp_earned = CONNECTIONS_XP_LOSS

    # --- Write Connections-specific row ---
    completion = ConnectionsDailyCompletion(
        user_id=current_user.id,
        puzzle_id=payload.puzzle_id,
        challenge_date=today,
        score=score,
        mistakes=payload.mistakes,
        duration_seconds=payload.duration_seconds,
        xp_earned=xp_earned,
        is_perfect=is_perfect,
        won=payload.won,
        completed_at=datetime.datetime.utcnow(),
    )
    db.add(completion)

    # --- Write generic GameResult row (for leaderboard / history) ---
    game_result = GameResult(
        user_id=current_user.id,
        game_type="connections",
        score=score,
        max_score=CONNECTIONS_MAX_SCORE,
        xp_earned=xp_earned,
        duration_ms=payload.duration_seconds * 1000,
        attempt_id=payload.attempt_id,
        played_at=datetime.datetime.utcnow(),
    )
    db.add(game_result)

    # --- Award XP ---
    current_user.xp += xp_earned

    try:
        await db.commit()
    except Exception:
        await db.rollback()
        # Check if it was a duplicate attempt_id (race condition).
        dup_result = await db.scalar(
            select(GameResult).where(
                GameResult.user_id == current_user.id,
                GameResult.attempt_id == payload.attempt_id,
            )
        )
        if dup_result is not None:
            return {
                "duplicate": True,
                "score": dup_result.score,
                "xp_earned": 0,
                "total_xp": current_user.xp,
                "is_perfect": False,
                "won": payload.won,
            }
        raise

    await db.refresh(completion)

    return {
        "duplicate": False,
        "score": score,
        "xp_earned": xp_earned,
        "total_xp": current_user.xp,
        "is_perfect": is_perfect,
        "won": payload.won,
    }


@router.get("/history")
async def get_connections_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
) -> list[dict[str, Any]]:
    """Full Connections history for the authenticated user, newest first."""
    result = await db.execute(
        select(ConnectionsDailyCompletion)
        .where(ConnectionsDailyCompletion.user_id == current_user.id)
        .order_by(desc(ConnectionsDailyCompletion.challenge_date))
    )
    rows = result.scalars().all()
    return [
        {
            "id": row.id,
            "puzzle_id": row.puzzle_id,
            "challenge_date": row.challenge_date.isoformat(),
            "score": row.score,
            "mistakes": row.mistakes,
            "duration_seconds": row.duration_seconds,
            "xp_earned": row.xp_earned,
            "is_perfect": row.is_perfect,
            "won": row.won,
            "completed_at": row.completed_at.isoformat(),
        }
        for row in rows
    ]


@router.get("/leaderboard")
async def get_connections_leaderboard(
    db: AsyncSession = Depends(get_async_db),
) -> list[dict[str, Any]]:
    """Top-20 players for today's puzzle (public, no auth required)."""
    today = datetime.date.today()
    result = await db.execute(
        select(User.full_name, ConnectionsDailyCompletion)
        .join(ConnectionsDailyCompletion, ConnectionsDailyCompletion.user_id == User.id)
        .where(ConnectionsDailyCompletion.challenge_date == today)
        .order_by(
            desc(ConnectionsDailyCompletion.score),
            ConnectionsDailyCompletion.duration_seconds,
        )
        .limit(20)
    )
    rows = result.all()
    return [
        {
            "rank": rank,
            "user_name": name,
            "score": row.score,
            "mistakes": row.mistakes,
            "duration_seconds": row.duration_seconds,
            "xp_earned": row.xp_earned,
            "is_perfect": row.is_perfect,
            "won": row.won,
        }
        for rank, (name, row) in enumerate(rows, start=1)
    ]
