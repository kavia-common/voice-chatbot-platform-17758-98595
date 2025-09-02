from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
import asyncpg

from src.core.db import get_db
from src.models.schemas import Session, SessionCreate
from src.repositories.sessions_repo import SessionsRepository

router = APIRouter()


@router.post(
    "",
    summary="Start session",
    description="Create a new chat session for a user (nullable user_id for anonymous).",
    response_model=Session,
)
async def start_session(payload: SessionCreate, db: asyncpg.Connection = Depends(get_db)):
    repo = SessionsRepository(db)
    session = await repo.create(payload.user_id, payload.title, payload.metadata)
    return session


@router.post(
    "/{session_id}/end",
    summary="End session",
    description="Mark session as ended and set ended_at timestamp.",
    response_model=Session,
)
async def end_session(session_id: str, db: asyncpg.Connection = Depends(get_db)):
    repo = SessionsRepository(db)
    session = await repo.end(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get(
    "/by-user/{user_id}",
    summary="List sessions by user",
    description="List sessions belonging to a user ordered by started_at descending.",
    response_model=List[Session],
)
async def list_sessions_by_user(
    user_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: asyncpg.Connection = Depends(get_db),
):
    repo = SessionsRepository(db)
    sessions = await repo.list_by_user(user_id, limit=limit, offset=offset)
    return sessions
