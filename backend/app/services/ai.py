import json
import logging
import time
import uuid
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.usage_event import UsageEvent
from app.services.llm.base import LLMResponse
from app.services.llm.cache import RedisCache, get_redis_cache
from app.services.llm.cerebras import CerebrasProvider
from app.services.llm.gemini import GeminiProvider
from app.services.llm.groq import GroqProvider
from app.services.llm.prompts import SUMMARIZE_PROMPT, TAGS_PROMPT
from app.services.llm.router import LLMRouter

logger = logging.getLogger(__name__)


class AIService:
    """Orchestrates LLM router, caching, and usage logging."""

    def __init__(self, router: LLMRouter, cache: RedisCache | None = None):
        self._router = router
        self._cache = cache

    async def summarize(
        self,
        text: str,
        user_id: uuid.UUID,
        db: AsyncSession,
        preferred_provider: str | None = None,
    ) -> AsyncIterator[str]:
        """Stream a summary of the given text. Yields token deltas."""
        prompt = SUMMARIZE_PROMPT.format(text=text)
        messages = [{"role": "user", "content": prompt}]

        start = time.perf_counter()
        provider_name, stream_iter = await self._router.stream(
            messages,
            preferred=preferred_provider,
            max_tokens=settings.AI_MAX_TOKENS,
            temperature=0.5,
        )

        collected: list[str] = []
        async for token in stream_iter:
            collected.append(token)
            yield token

        latency_ms = (time.perf_counter() - start) * 1000
        full_content = "".join(collected)

        # Log usage event (approximate token counts for streaming)
        try:
            event = UsageEvent(
                user_id=user_id,
                kind="summarize",
                provider=provider_name,
                model=self._get_model_for_provider(provider_name),
                tokens_in=len(text.split()) * 2,  # approximate
                tokens_out=len(full_content.split()) * 2,  # approximate
                latency_ms=latency_ms,
            )
            db.add(event)
            await db.commit()
        except Exception as e:
            logger.warning(f"Failed to log usage event: {e}")

    async def generate_tags(
        self,
        title: str,
        content: str,
        user_id: uuid.UUID,
        db: AsyncSession,
        preferred_provider: str | None = None,
    ) -> list[str]:
        """Generate tags for content. Returns a list of tag strings."""
        prompt = TAGS_PROMPT.format(title=title, content=content)
        messages = [{"role": "user", "content": prompt}]

        # Determine the provider chain key for caching
        # Use the preferred provider + order to build a stable cache key
        chain_key = preferred_provider or ",".join(
            name for name in self._router._order if name in self._router._providers
        )

        # Check cache
        if self._cache:
            cache_key = RedisCache.build_key("tags", chain_key, prompt)
            cached = await self._cache.get(cache_key)
            if cached:
                try:
                    return json.loads(cached)
                except json.JSONDecodeError:
                    pass

        response: LLMResponse = await self._router.chat(
            messages,
            preferred=preferred_provider,
            max_tokens=256,
            temperature=0.3,
        )

        # Parse JSON array from response
        tags = self._parse_tags(response.content)

        # Cache result using actual provider/model from response
        if self._cache:
            cache_key = RedisCache.build_key("tags", f"{response.provider}:{response.model}", prompt)
            await self._cache.set(cache_key, json.dumps(tags), ttl=settings.AI_CACHE_TTL_S)

        # Log usage event
        try:
            event = UsageEvent(
                user_id=user_id,
                kind="tags",
                provider=response.provider,
                model=response.model,
                tokens_in=response.tokens_in,
                tokens_out=response.tokens_out,
                latency_ms=response.latency_ms,
            )
            db.add(event)
            await db.commit()
        except Exception as e:
            logger.warning(f"Failed to log usage event: {e}")

        return tags

    def _parse_tags(self, content: str) -> list[str]:
        """Parse a JSON array of tags from LLM response."""
        content = content.strip()
        # Handle markdown code blocks
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1]) if len(lines) > 2 else content

        try:
            tags = json.loads(content)
            if isinstance(tags, list):
                return [str(t).lower().strip() for t in tags[:5]]
        except json.JSONDecodeError:
            pass

        # Fallback: try to find a JSON array in the content
        start = content.find("[")
        end = content.rfind("]")
        if start != -1 and end != -1:
            try:
                tags = json.loads(content[start : end + 1])
                if isinstance(tags, list):
                    return [str(t).lower().strip() for t in tags[:5]]
            except json.JSONDecodeError:
                pass

        return []

    def _get_model_for_provider(self, provider_name: str) -> str:
        """Get the configured model name for a provider."""
        model_map = {
            "cerebras": settings.CEREBRAS_MODEL,
            "groq": settings.GROQ_MODEL,
            "gemini": settings.GEMINI_MODEL,
        }
        return model_map.get(provider_name, "unknown")

    @property
    def router(self) -> LLMRouter:
        return self._router


_ai_service: AIService | None = None


async def get_ai_service() -> AIService:
    """Factory function to build the AI service from config."""
    global _ai_service

    if _ai_service is not None:
        return _ai_service

    # Build providers
    providers: dict = {}

    if settings.CEREBRAS_API_KEY:
        providers["cerebras"] = CerebrasProvider(
            api_key=settings.CEREBRAS_API_KEY,
            model=settings.CEREBRAS_MODEL,
            base_url=settings.CEREBRAS_BASE_URL,
            timeout=settings.AI_REQUEST_TIMEOUT_S,
        )

    if settings.GROQ_API_KEY:
        providers["groq"] = GroqProvider(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            base_url=settings.GROQ_BASE_URL,
            timeout=settings.AI_REQUEST_TIMEOUT_S,
        )

    if settings.GEMINI_API_KEY:
        providers["gemini"] = GeminiProvider(
            api_key=settings.GEMINI_API_KEY,
            model=settings.GEMINI_MODEL,
            timeout=settings.AI_REQUEST_TIMEOUT_S,
        )

    # Parse provider order
    order = [p.strip() for p in settings.AI_PROVIDER_ORDER.split(",") if p.strip()]

    router = LLMRouter(providers=providers, order=order)

    # Try to get Redis cache (non-blocking)
    cache = await get_redis_cache(settings.REDIS_URL)

    _ai_service = AIService(router=router, cache=cache)
    return _ai_service


def reset_ai_service() -> None:
    """Reset the cached AI service (useful for testing)."""
    global _ai_service
    _ai_service = None
