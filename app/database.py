from __future__ import annotations

from typing import AsyncGenerator

import psycopg
from psycopg_pool import AsyncConnectionPool

from app.config import settings

_pool: AsyncConnectionPool | None = None


async def init_pool() -> None:
    global _pool
    _pool = AsyncConnectionPool(
        conninfo=settings.database_url,
        min_size=settings.db_min_connections,
        max_size=settings.db_max_connections,
        open=False,
    )
    await _pool.open()


async def init_db() -> None:
    if _pool is None:
        raise RuntimeError("Database pool is not initialized")
    async with _pool.connection() as conn:
        await conn.set_autocommit(True)
        await conn.execute("GRANT CREATE ON SCHEMA public TO CURRENT_USER")
    async with _pool.connection() as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id           SERIAL PRIMARY KEY,
                short_code   VARCHAR(32)  NOT NULL UNIQUE,
                original_url TEXT         NOT NULL,
                created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
                visit_count  INTEGER      NOT NULL DEFAULT 0
            )
            """
        )


async def close_pool() -> None:
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


async def get_conn() -> AsyncGenerator[psycopg.AsyncConnection, None]:
    if _pool is None:
        raise RuntimeError("Database pool is not initialized")
    async with _pool.connection() as conn:
        yield conn
