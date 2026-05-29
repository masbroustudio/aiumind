import logging
from collections.abc import AsyncIterator

from app.services.llm.base import LLMProvider, LLMResponse

logger = logging.getLogger(__name__)


class LLMRouter:
    """Routes LLM requests across multiple providers with fallback."""

    def __init__(self, providers: dict[str, LLMProvider], order: list[str]):
        self._providers = providers
        self._order = order

    def _chain(self, preferred: str | None = None) -> list[tuple[str, LLMProvider]]:
        """Return ordered list of (name, provider) starting with preferred."""
        chain: list[tuple[str, LLMProvider]] = []

        if preferred and preferred in self._providers:
            chain.append((preferred, self._providers[preferred]))

        for name in self._order:
            if name in self._providers and (name, self._providers[name]) not in chain:
                chain.append((name, self._providers[name]))

        return chain

    async def chat(
        self,
        messages: list[dict[str, str]],
        preferred: str | None = None,
        **kwargs,
    ) -> LLMResponse:
        """Try each provider in order until one succeeds."""
        chain = self._chain(preferred)
        last_error: Exception | None = None

        for name, provider in chain:
            try:
                logger.debug(f"Trying provider: {name}")
                return await provider.chat(messages, **kwargs)
            except Exception as e:
                logger.warning(f"Provider {name} failed: {e}")
                last_error = e
                continue

        raise RuntimeError(
            f"All providers failed. Last error: {last_error}"
        )

    async def stream(
        self,
        messages: list[dict[str, str]],
        preferred: str | None = None,
        **kwargs,
    ) -> tuple[str, AsyncIterator[str]]:
        """Try each provider for streaming until one succeeds.

        Returns (provider_name, token_iterator).
        """
        chain = self._chain(preferred)
        last_error: Exception | None = None

        for name, provider in chain:
            try:
                logger.debug(f"Trying streaming provider: {name}")
                iterator = await provider.stream(messages, **kwargs)  # type: ignore[misc]
                return name, iterator
            except Exception as e:
                logger.warning(f"Streaming provider {name} failed: {e}")
                last_error = e
                continue

        raise RuntimeError(
            f"All streaming providers failed. Last error: {last_error}"
        )

    async def get_healthy_providers(self) -> dict[str, bool]:
        """Return health status for each provider."""
        result: dict[str, bool] = {}
        for name, provider in self._providers.items():
            try:
                result[name] = await provider.healthy()
            except Exception:
                result[name] = False
        return result
