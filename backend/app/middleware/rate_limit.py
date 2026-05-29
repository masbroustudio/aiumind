from __future__ import annotations

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings


def _create_limiter() -> Limiter:
    """Create a slowapi Limiter with in-memory storage.

    Uses in-memory storage for simplicity and reliability. Redis-backed
    storage can be configured by setting storage_uri to REDIS_URL if
    multi-process rate limiting is needed.
    """
    return Limiter(
        key_func=get_remote_address,
        default_limits=[f"{settings.RATE_LIMIT_GLOBAL_PER_MIN}/minute"],
    )


limiter = _create_limiter()


def get_auth_rate_limit() -> str:
    return f"{settings.RATE_LIMIT_AUTH_PER_MIN}/minute"


def get_ai_rate_limit() -> str:
    return f"{settings.RATE_LIMIT_AI_PER_MIN}/minute"
