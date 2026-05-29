import abc
from collections.abc import AsyncIterator
from dataclasses import dataclass


@dataclass
class LLMResponse:
    """Response from an LLM provider."""

    content: str
    provider: str
    model: str
    tokens_in: int
    tokens_out: int
    latency_ms: float


class LLMProvider(abc.ABC):
    """Abstract base class for LLM providers."""

    @abc.abstractmethod
    async def chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        """Send a chat completion request and return the full response."""
        ...

    @abc.abstractmethod
    async def stream(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        """Stream chat completion tokens as an async iterator."""
        ...

    @abc.abstractmethod
    async def healthy(self) -> bool:
        """Check if the provider is available and configured."""
        ...
