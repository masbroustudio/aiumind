import asyncio
import logging
import time
from collections.abc import AsyncIterator

from app.services.llm.base import LLMProvider, LLMResponse

logger = logging.getLogger(__name__)


class GeminiProvider(LLMProvider):
    """LLM provider using Google Gemini API via google-genai SDK."""

    def __init__(self, api_key: str, model: str, timeout: int = 30):
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._api_key = api_key
        self._model = model
        self._timeout = timeout

    def _convert_messages(self, messages: list[dict[str, str]]) -> tuple[str | None, str]:
        """Convert OpenAI-style messages to Gemini format.

        Returns (system_instruction, user_content) for simple prompt usage.
        """
        system_parts: list[str] = []
        user_parts: list[str] = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                system_parts.append(content)
            else:
                user_parts.append(content)

        system_instruction = "\n".join(system_parts) if system_parts else None
        user_content = "\n".join(user_parts)
        return system_instruction, user_content

    async def chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        from google.genai import types

        system_instruction, user_content = self._convert_messages(messages)

        config = types.GenerateContentConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
            system_instruction=system_instruction,
        )

        start = time.perf_counter()
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self._client.models.generate_content(
                model=self._model,
                contents=user_content,
                config=config,
            ),
        )
        latency_ms = (time.perf_counter() - start) * 1000

        content = response.text or ""
        tokens_in = 0
        tokens_out = 0
        if response.usage_metadata:
            tokens_in = response.usage_metadata.prompt_token_count or 0
            tokens_out = response.usage_metadata.candidates_token_count or 0

        return LLMResponse(
            content=content,
            provider="gemini",
            model=self._model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latency_ms=latency_ms,
        )

    async def stream(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        from google.genai import types

        system_instruction, user_content = self._convert_messages(messages)

        config = types.GenerateContentConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
            system_instruction=system_instruction,
        )

        loop = asyncio.get_event_loop()
        queue: asyncio.Queue[str | None] = asyncio.Queue()

        def _produce_chunks():
            """Run the blocking SDK iteration in a thread and push chunks to the queue."""
            try:
                response_iter = self._client.models.generate_content_stream(
                    model=self._model,
                    contents=user_content,
                    config=config,
                )
                for chunk in response_iter:
                    if chunk.text:
                        loop.call_soon_threadsafe(queue.put_nowait, chunk.text)
            finally:
                loop.call_soon_threadsafe(queue.put_nowait, None)

        # Start the blocking iteration in a background thread
        asyncio.get_event_loop().run_in_executor(None, _produce_chunks)

        # Yield chunks as they arrive from the queue
        while True:
            item = await queue.get()
            if item is None:
                break
            yield item

    async def healthy(self) -> bool:
        return bool(self._api_key)
