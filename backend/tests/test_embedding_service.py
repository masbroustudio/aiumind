import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.embedding import (
    EmbeddingService,
    reset_embedding_service,
)


@pytest.fixture(autouse=True)
def reset_service():
    """Reset the cached embedding service before each test."""
    reset_embedding_service()
    yield
    reset_embedding_service()


def test_get_embedding_service_gemini():
    """get_embedding_service returns GeminiEmbeddingService when provider is gemini."""
    with patch("app.services.embedding.settings") as mock_settings:
        mock_settings.EMBEDDING_PROVIDER = "gemini"
        mock_settings.GEMINI_API_KEY = "test-key"
        mock_settings.EMBEDDING_MODEL = "text-embedding-004"
        mock_settings.EMBEDDING_DIM = 768

        with patch("app.services.embedding.GeminiEmbeddingService") as mock_cls:
            mock_instance = MagicMock(spec=EmbeddingService)
            mock_cls.return_value = mock_instance

            from app.services.embedding import get_embedding_service

            service = get_embedding_service()
            assert service is mock_instance
            mock_cls.assert_called_once_with(
                api_key="test-key",
                model="text-embedding-004",
                dim=768,
            )


def test_get_embedding_service_local():
    """get_embedding_service returns LocalEmbeddingService when provider is local."""
    with patch("app.services.embedding.settings") as mock_settings:
        mock_settings.EMBEDDING_PROVIDER = "local"
        mock_settings.EMBEDDING_MODEL = "all-MiniLM-L6-v2"
        mock_settings.EMBEDDING_DIM = 384

        with patch("app.services.embedding.LocalEmbeddingService") as mock_cls:
            mock_instance = MagicMock(spec=EmbeddingService)
            mock_cls.return_value = mock_instance

            from app.services.embedding import get_embedding_service

            service = get_embedding_service()
            assert service is mock_instance
            mock_cls.assert_called_once_with(
                model_name="all-MiniLM-L6-v2",
                dim=384,
            )


def test_get_embedding_service_unknown_provider():
    """get_embedding_service raises ValueError for unknown provider."""
    with patch("app.services.embedding.settings") as mock_settings:
        mock_settings.EMBEDDING_PROVIDER = "unknown"

        from app.services.embedding import get_embedding_service

        with pytest.raises(ValueError, match="Unknown embedding provider"):
            get_embedding_service()


@pytest.mark.asyncio
async def test_embed_node_success():
    """embed_node chunks content, embeds it, and saves chunks."""
    node_id = uuid.uuid4()
    user_id = uuid.uuid4()

    fake_node = MagicMock()
    fake_node.id = node_id
    fake_node.user_id = user_id
    fake_node.title = "Test Node"
    fake_node.content = "Some test content for embedding."

    fake_embedding = [[0.1] * 768]

    mock_embedding_service = AsyncMock(spec=EmbeddingService)
    mock_embedding_service.embed.return_value = fake_embedding

    mock_session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = fake_node
    mock_session.execute.return_value = mock_result
    mock_session.commit = AsyncMock()

    with (
        patch("app.services.embedding_task.get_embedding_service") as mock_get_svc,
        patch("app.services.embedding_task.async_session") as mock_session_factory,
        patch("app.services.embedding_task.chunk_repo") as mock_chunk_repo,
        patch("app.services.embedding_task.chunk_text") as mock_chunk_text,
    ):
        mock_get_svc.return_value = mock_embedding_service
        mock_session_factory.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_factory.return_value.__aexit__ = AsyncMock(return_value=None)
        mock_chunk_text.return_value = ["Test Node\n\nSome test content for embedding."]
        mock_chunk_repo.delete_chunks_by_node_id = AsyncMock()
        mock_chunk_repo.create_chunks = AsyncMock()

        from app.services.embedding_task import embed_node

        await embed_node(node_id, user_id)

        mock_embedding_service.embed.assert_called_once()
        mock_chunk_repo.delete_chunks_by_node_id.assert_called_once_with(mock_session, node_id)
        mock_chunk_repo.create_chunks.assert_called_once()


@pytest.mark.asyncio
async def test_embed_node_no_content():
    """embed_node with empty content deletes existing chunks."""
    node_id = uuid.uuid4()
    user_id = uuid.uuid4()

    fake_node = MagicMock()
    fake_node.id = node_id
    fake_node.user_id = user_id
    fake_node.title = "Empty Node"
    fake_node.content = None

    mock_embedding_service = AsyncMock(spec=EmbeddingService)

    mock_session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = fake_node
    mock_session.execute.return_value = mock_result
    mock_session.commit = AsyncMock()

    with (
        patch("app.services.embedding_task.get_embedding_service") as mock_get_svc,
        patch("app.services.embedding_task.async_session") as mock_session_factory,
        patch("app.services.embedding_task.chunk_repo") as mock_chunk_repo,
        patch("app.services.embedding_task.chunk_text") as mock_chunk_text,
    ):
        mock_get_svc.return_value = mock_embedding_service
        mock_session_factory.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_factory.return_value.__aexit__ = AsyncMock(return_value=None)
        # Empty node title only produces a chunk that is short
        mock_chunk_text.return_value = []
        mock_chunk_repo.delete_chunks_by_node_id = AsyncMock()

        from app.services.embedding_task import embed_node

        await embed_node(node_id, user_id)

        mock_chunk_repo.delete_chunks_by_node_id.assert_called_once_with(mock_session, node_id)
        mock_session.commit.assert_called_once()
        # embed should not be called since there are no chunks
        mock_embedding_service.embed.assert_not_called()
