import hashlib
import logging

logger = logging.getLogger(__name__)


class RedisCache:
    """Async Redis cache for LLM responses. Gracefully handles failures."""

    def __init__(self, redis_client):
        self._redis = redis_client

    @staticmethod
    def build_key(provider: str, model: str, prompt_text: str) -> str:
        """Build cache key as sha256 of provider:model:prompt."""
        raw = f"{provider}:{model}:{prompt_text}"
        return hashlib.sha256(raw.encode()).hexdigest()

    async def get(self, key: str) -> str | None:
        """Get cached value. Returns None on any failure."""
        try:
            value = await self._redis.get(key)
            if value is not None:
                return value.decode() if isinstance(value, bytes) else value
            return None
        except Exception as e:
            logger.debug(f"Redis GET failed (non-fatal): {e}")
            return None

    async def set(self, key: str, value: str, ttl: int = 3600) -> None:
        """Set cached value with TTL. Silently fails."""
        try:
            await self._redis.set(key, value, ex=ttl)
        except Exception as e:
            logger.debug(f"Redis SET failed (non-fatal): {e}")


async def get_redis_cache(redis_url: str) -> RedisCache | None:
    """Factory that returns a RedisCache or None if connection fails."""
    try:
        import redis.asyncio as aioredis

        client = aioredis.from_url(redis_url, decode_responses=True)
        await client.ping()
        return RedisCache(client)
    except Exception as e:
        logger.warning(f"Redis unavailable, caching disabled: {e}")
        return None
