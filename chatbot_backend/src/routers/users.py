from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
import asyncpg

from src.core.db import get_db
from src.models.schemas import User, UserCreate
from src.repositories.users_repo import UsersRepository

router = APIRouter()


@router.post(
    "",
    summary="Create user",
    description="Create a new user with optional email/display_name/external_id.",
    response_model=User,
)
async def create_user(payload: UserCreate, db: asyncpg.Connection = Depends(get_db)):
    repo = UsersRepository(db)
    user = await repo.create(payload.email, payload.display_name, payload.external_id)
    return user


@router.get(
    "/{user_id}",
    summary="Get user",
    description="Fetch a user by ID.",
    response_model=User,
)
async def get_user(user_id: str, db: asyncpg.Connection = Depends(get_db)):
    repo = UsersRepository(db)
    user = await repo.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get(
    "",
    summary="List users",
    description="List users with pagination.",
    response_model=List[User],
)
async def list_users(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: asyncpg.Connection = Depends(get_db),
):
    repo = UsersRepository(db)
    users = await repo.list(limit=limit, offset=offset)
    return users
