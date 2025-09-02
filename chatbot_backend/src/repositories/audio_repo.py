from typing import Any, Dict, List, Optional
import asyncpg


class AudioRepository:
    """Audio records data access layer."""

    def __init__(self, conn: asyncpg.Connection):
        self.conn = conn

    async def create(
        self,
        session_id: str,
        message_id: Optional[str],
        user_id: Optional[str],
        sample_rate_hz: int,
        format: str,
        channels: int,
        bit_depth: int,
        duration_ms: Optional[int],
        size_bytes: Optional[int],
        storage_uri: str,
        metadata: Dict[str, Any],
    ) -> Dict[str, Any]:
        row = await self.conn.fetchrow(
            """
            INSERT INTO audio_records (session_id, message_id, user_id, sample_rate_hz, format, channels, bit_depth, duration_ms, size_bytes, storage_uri, metadata)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11::jsonb)
            RETURNING id::text, session_id::text, message_id::text, user_id::text, sample_rate_hz, format, channels, bit_depth, duration_ms, size_bytes, storage_uri, metadata, created_at
            """,
            session_id, message_id, user_id, sample_rate_hz, format, channels, bit_depth, duration_ms, size_bytes, storage_uri, metadata
        )
        return dict(row)

    async def list_by_session(self, session_id: str, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        rows = await self.conn.fetch(
            """
            SELECT id::text, session_id::text, message_id::text, user_id::text, sample_rate_hz, format, channels, bit_depth, duration_ms, size_bytes, storage_uri, metadata, created_at
            FROM audio_records
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
            """,
            session_id, limit, offset
        )
        return [dict(r) for r] in rows
