from __future__ import annotations

from typing import Any

import redis.asyncio as aioredis
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db

router = APIRouter()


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
        client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        try:
            await client.ping()
            return "ok"
        finally:
            await client.aclose()
    except Exception:
        return "error"


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    db_status = await _check_db(db)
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
