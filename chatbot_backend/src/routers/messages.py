from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
import asyncpg

from src.core.db import get_db
from src.models.schemas import Message, MessageCreate
from src.repositories.messages_repo import MessagesRepository

router = APIRouter()


@router.post(
    "",
    summary="Create message",
    description="Create a message within a session with role=user|assistant|system.",
    response_model=Message,
)
async def create_message(payload: MessageCreate, db: asyncpg.Connection = Depends(get_db)):
    repo = MessagesRepository(db)
    message = await repo.create(payload.session_id, payload.user_id, payload.role, payload.content, payload.metadata)
    return message


@router.get(
    "/by-session/{session_id}",
    summary="List messages by session",
    description="Get chat history for a session with optional transcript and audio metadata.",
    response_model=List[Message],
)
async def list_messages_by_session(session_id: str, db: asyncpg.Connection = Depends(get_db)):
    repo = MessagesRepository(db)
    rows = await repo.list_by_session(session_id)
    # Return only message fields consistent with Message schema
    messages = []
    for r in rows:
        messages.append({
            "id": r["id"],
            "session_id": r["session_id"],
            "user_id": r.get("user_id"),
            "role": r["role"],
            "content": r["content"],
            "metadata": r["metadata"],
            "created_at": r["created_at"],
            "deleted_at": r.get("deleted_at"),
        })
    return messages


@router.delete(
    "/{message_id}",
    summary="Soft delete message",
    description="Soft delete a message by setting deleted_at.",
)
async def delete_message(message_id: str, db: asyncpg.Connection = Depends(get_db)):
    repo = MessagesRepository(db)
    await repo.soft_delete(message_id)
    return {"status": "ok"}
