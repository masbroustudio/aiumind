from __future__ import annotations

from typing import Any

import redis.asyncio as aioredis
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db

router = APIRouter()

# Shared Redis client (lazy singleton) to avoid connection churn on health checks
_redis_client: aioredis.Redis | None = None


def _get_redis_client() -> aioredis.Redis:
    """Get or create a shared Redis client for health checks."""
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis_client


async def _check_db(db: AsyncSession) -> str:
    """Run a simple SELECT 1 to verify DB connectivity."""
    try:
        await db.execute(text("SELECT 1"))
        return "ok"
    except Exception:
        return "error"


async def _check_redis() -> str:
    """Run a PING against Redis to verify connectivity."""
    try:
        client = _get_redis_client()
        await client.ping()
        return "ok"
    except Exception:
        return "error"


async def _get_db_optional():
    """Attempt to get a DB session without raising on pool exhaustion."""
    try:
        async for session in get_db():
            yield session
            return
    except Exception:
        yield None


@router.get("/health")
async def health_check(db: AsyncSession | None = Depends(_get_db_optional)) -> dict[str, Any]:
    if db is not None:
        db_status = await _check_db(db)
    else:
        db_status = "error"

    redis_status = await _check_redis()

    all_ok = db_status == "ok" and redis_status == "ok"

    return {
        "status": "healthy" if all_ok else "degraded",
        "checks": {
            "db": db_status,
            "redis": redis_status,
        },
        "app_name": settings.APP_NAME,
        "version": "0.1.0",
    }
