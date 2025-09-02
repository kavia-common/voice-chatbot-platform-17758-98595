from typing import Any, Dict, List, Optional
import asyncpg


class TranscriptsRepository:
    """Transcripts data access layer."""

    def __init__(self, conn: asyncpg.Connection):
        self.conn = conn

    async def create(
        self,
        session_id: str,
        message_id: Optional[str],
        user_id: Optional[str],
        language: Optional[str],
        text: str,
        confidence: Optional[float],
        metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        row = await self.conn.fetchrow(
            """
            INSERT INTO transcripts (session_id, message_id, user_id, language, text, confidence, metadata)
            VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb)
            RETURNING id::text, session_id::text, message_id::text, user_id::text, language, text, confidence, metadata, created_at
            """,
            session_id, message_id, user_id, language, text, confidence, metadata
        )
        return dict(row)

    async def list_by_session(self, session_id: str, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        rows = await self.conn.fetch(
            """
            SELECT id::text, session_id::text, message_id::text, user_id::text, language, text, confidence, metadata, created_at
            FROM transcripts
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
            """,
            session_id, limit, offset
        )
        return [dict(r) for r in rows]
