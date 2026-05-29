from __future__ import annotations

from slowapi import Limiter
from starlette.requests import Request

from app.core.config import settings


def _get_client_ip(request: Request) -> str:
    """Extract the real client IP, respecting X-Forwarded-For behind a proxy."""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # X-Forwarded-For can be a comma-separated list; first entry is the client
        return forwarded_for.split(",")[0].strip()
    # Fall back to the direct connection IP
    if request.client:
        return request.client.host
    return "127.0.0.1"


def _create_limiter() -> Limiter:
    """Create a slowapi Limiter with in-memory storage.

    Uses in-memory storage for simplicity and reliability. Redis-backed
    storage can be configured by setting storage_uri to REDIS_URL if
    multi-process rate limiting is needed.
    """
    return Limiter(
        key_func=_get_client_ip,
        default_limits=[f"{settings.RATE_LIMIT_GLOBAL_PER_MIN}/minute"],
    )


limiter = _create_limiter()


def get_auth_rate_limit() -> str:
    return f"{settings.RATE_LIMIT_AUTH_PER_MIN}/minute"


def get_ai_rate_limit() -> str:
    return f"{settings.RATE_LIMIT_AI_PER_MIN}/minute"
