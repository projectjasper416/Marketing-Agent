from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import asyncpg

from config import settings

_pool: asyncpg.Pool | None = None


async def create_pool(database_url: str | None = None) -> asyncpg.Pool:
    return await asyncpg.create_pool(database_url or settings.database_url)


async def startup_pool(database_url: str | None = None) -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await create_pool(database_url)
    return _pool


async def shutdown_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


def get_pool() -> asyncpg.Pool:
    if _pool is None:
        raise RuntimeError("Database pool has not been initialized")
    return _pool


@asynccontextmanager
async def tenant_connection(tenant_id: str) -> AsyncIterator[asyncpg.Connection]:
    pool = get_pool()
    async with pool.acquire() as connection:
        async with connection.transaction():
            await set_tenant_id(connection, tenant_id)
            yield connection


async def set_tenant_id(connection: asyncpg.Connection, tenant_id: str) -> None:
    await connection.execute("SELECT set_config('app.tenant_id', $1, true)", tenant_id)


async def fetchrow_for_tenant(tenant_id: str, query: str, *args: Any) -> asyncpg.Record | None:
    async with tenant_connection(tenant_id) as connection:
        return await connection.fetchrow(query, *args)


async def execute_for_tenant(tenant_id: str, query: str, *args: Any) -> str:
    async with tenant_connection(tenant_id) as connection:
        return await connection.execute(query, *args)
