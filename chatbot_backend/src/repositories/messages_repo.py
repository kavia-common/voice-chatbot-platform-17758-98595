from typing import Any, Dict, List, Optional
import asyncpg


class MessagesRepository:
    """Messages data access layer."""

    def __init__(self, conn: asyncpg.Connection):
        self.conn = conn

    async def create(self, session_id: str, user_id: Optional[str], role: str, content: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        row = await self.conn.fetchrow(
            """
            INSERT INTO messages (session_id, user_id, role, content, metadata)
            VALUES ($1, $2, $3::message_role, $4, $5::jsonb)
            RETURNING id::text, session_id::text, user_id::text, role::text, content, metadata, created_at, deleted_at
            """,
            session_id, user_id, role, content, metadata
        )
        return dict(row)

    async def list_by_session(self, session_id: str) -> List[Dict[str, Any]]:
        rows = await self.conn.fetch(
            """
            SELECT m.id::text, m.session_id::text, m.user_id::text, m.role::text, m.content, m.metadata, m.created_at, m.deleted_at,
                   t.text AS transcript_text, a.storage_uri
            FROM messages m
            LEFT JOIN transcripts t ON t.message_id = m.id
            LEFT JOIN audio_records a ON a.message_id = m.id
            WHERE m.session_id = $1 AND m.deleted_at IS NULL
            ORDER BY m.created_at ASC
            """,
            session_id
        )
        return [dict(r) for r in rows]

    async def soft_delete(self, message_id: str) -> None:
        await self.conn.execute(
            """
            UPDATE messages SET deleted_at = NOW() WHERE id = $1
            """,
            message_id
        )
