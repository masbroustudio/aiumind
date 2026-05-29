import abc
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService(abc.ABC):
    """Abstract base class for embedding services."""

    @abc.abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a list of texts, returning a list of embedding vectors."""
        ...

    @property
    @abc.abstractmethod
    def dimension(self) -> int:
        """Return the embedding dimension."""
        ...


class GeminiEmbeddingService(EmbeddingService):
    """Embedding service using Google Gemini API."""

    def __init__(self, api_key: str, model: str, dim: int):
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._dim = dim

    @property
    def dimension(self) -> int:
        return self._dim

    async def embed(self, texts: list[str]) -> list[list[float]]:
        import asyncio

        # The genai SDK embed_content is synchronous, run in thread
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: self._client.models.embed_content(
                model=self._model,
                contents=texts,
            ),
        )
        return [list(e.values) for e in result.embeddings]


class LocalEmbeddingService(EmbeddingService):
    """Embedding service using local sentence-transformers model."""

    def __init__(self, model_name: str, dim: int):
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer(model_name)
        self._dim = dim

    @property
    def dimension(self) -> int:
        return self._dim

    async def embed(self, texts: list[str]) -> list[list[float]]:
        import asyncio

        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            lambda: self._model.encode(texts, show_progress_bar=False).tolist(),
        )
        return embeddings


_embedding_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    """Factory function to get the configured embedding service."""
    global _embedding_service

    if _embedding_service is not None:
        return _embedding_service

    provider = settings.EMBEDDING_PROVIDER

    if provider == "gemini":
        if not settings.GEMINI_API_KEY:
            logger.warning(
                "GEMINI_API_KEY not set. Embedding operations will fail. "
                "Set GEMINI_API_KEY or switch to EMBEDDING_PROVIDER=local."
            )
        _embedding_service = GeminiEmbeddingService(
            api_key=settings.GEMINI_API_KEY,
            model=settings.EMBEDDING_MODEL,
            dim=settings.EMBEDDING_DIM,
        )
    elif provider == "local":
        _embedding_service = LocalEmbeddingService(
            model_name=settings.EMBEDDING_MODEL,
            dim=settings.EMBEDDING_DIM,
        )
    else:
        raise ValueError(f"Unknown embedding provider: {provider}")

    return _embedding_service


def reset_embedding_service() -> None:
    """Reset the cached embedding service (useful for testing)."""
    global _embedding_service
    _embedding_service = None
