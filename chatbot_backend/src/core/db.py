import asyncpg
from typing import AsyncIterator, Optional

from src.core.config import get_settings

_pool: Optional[asyncpg.Pool] = None


async def init_db_pool() -> None:
    """
    Initialize a global asyncpg pool.
    Called from app startup event in the application lifespan.
    """
    global _pool
    settings = get_settings()
    if not settings.DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is required")
    _pool = await asyncpg.create_pool(dsn=settings.DATABASE_URL, min_size=1, max_size=10)


async def close_db_pool() -> None:
    """Close the global asyncpg pool."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


# PUBLIC_INTERFACE
async def get_db() -> AsyncIterator[asyncpg.Connection]:
    """
    Dependency that acquires a connection from the pool and yields it.
    Ensures the connection is released back to the pool afterwards.
    """
    if _pool is None:
        await init_db_pool()
    assert _pool is not None
    async with _pool.acquire() as conn:
        yield conn
