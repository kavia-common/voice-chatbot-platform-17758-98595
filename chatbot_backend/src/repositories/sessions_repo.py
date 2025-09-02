from typing import Any, Dict, List, Optional
import asyncpg


class SessionsRepository:
    """Sessions data access layer."""

    def __init__(self, conn: asyncpg.Connection):
        self.conn = conn

    async def create(self, user_id: Optional[str], title: Optional[str], metadata: Dict[str, Any]) -> Dict[str, Any]:
        row = await self.conn.fetchrow(
            """
            INSERT INTO sessions (user_id, title, metadata, status)
            VALUES ($1, $2, $3::jsonb, 'active')
            RETURNING id::text, user_id::text, title, status, started_at, ended_at, metadata, created_at, updated_at
            """,
            user_id, title, metadata
        )
        return dict(row)

    async def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        row = await self.conn.fetchrow(
            """
            SELECT id::text, user_id::text, title, status, started_at, ended_at, metadata, created_at, updated_at
            FROM sessions WHERE id = $1
            """,
            session_id
        )
        return dict(row) if row else None

    async def end(self, session_id: str) -> Optional[Dict[str, Any]]:
        row = await self.conn.fetchrow(
            """
            UPDATE sessions
            SET status='ended', ended_at = NOW()
            WHERE id = $1
            RETURNING id::text, user_id::text, title, status, started_at, ended_at, metadata, created_at, updated_at
            """,
            session_id
        )
        return dict(row) if row else None

    async def list_by_user(self, user_id: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        rows = await self.conn.fetch(
            """
            SELECT id::text, user_id::text, title, status, started_at, ended_at, metadata, created_at, updated_at
            FROM sessions
            WHERE user_id = $1
            ORDER BY started_at DESC
            LIMIT $2 OFFSET $3
            """,
            user_id, limit, offset
        )
        return [dict(r) for r in rows]
