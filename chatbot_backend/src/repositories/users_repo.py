from typing import Optional, List, Dict, Any
import asyncpg


class UsersRepository:
    """Users data access layer."""

    def __init__(self, conn: asyncpg.Connection):
        self.conn = conn

    async def create(self, email: Optional[str], display_name: Optional[str], external_id: Optional[str]) -> Dict[str, Any]:
        row = await self.conn.fetchrow(
            """
            INSERT INTO users (email, display_name, external_id)
            VALUES ($1, $2, $3)
            RETURNING id::text, email, display_name, external_id, created_at, updated_at
            """,
            email, display_name, external_id
        )
        return dict(row)

    async def get(self, user_id: str) -> Optional[Dict[str, Any]]:
        row = await self.conn.fetchrow(
            """
            SELECT id::text, email, display_name, external_id, created_at, updated_at
            FROM users WHERE id = $1
            """,
            user_id
        )
        return dict(row) if row else None

    async def list(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        rows = await self.conn.fetch(
            """
            SELECT id::text, email, display_name, external_id, created_at, updated_at
            FROM users
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
            """,
            limit, offset
        )
        return [dict(r) for r in rows]
