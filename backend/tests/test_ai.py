import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
from app.models.user import User
from app.services.ai import reset_ai_service
from app.services.auth import AuthService
from app.services.llm.base import LLMResponse


def _make_fake_user(user_id: uuid.UUID | None = None) -> User:
    user = MagicMock(spec=User)
    user.id = user_id or uuid.uuid4()
    user.email = "test@example.com"
    user.name = "Test User"
    user.avatar_url = None
    user.role = "user"
    user.is_active = True
    user.is_verified = False
    user.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    user.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    user.password_hash = "hashed"
    return user


def _mock_db_session():
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
    session.delete = AsyncMock()
    return session


@pytest.fixture(autouse=True)
def _reset_ai():
    """Reset the AI service singleton before each test."""
    reset_ai_service()
    yield
    reset_ai_service()


@pytest.fixture
def mock_db():
    session = _mock_db_session()

    async def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db
    yield session
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def fake_user():
    return _make_fake_user()


@pytest.fixture
def auth_headers(fake_user):
    token = AuthService.create_access_token(str(fake_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_llm_response():
    return LLMResponse(
        content="This is a summary.",
        provider="cerebras",
        model="llama-4-scout-17b-16e-instruct",
        tokens_in=50,
        tokens_out=20,
        latency_ms=150.0,
    )


async def _mock_stream_iterator():
    """A mock async iterator that yields tokens."""
    tokens = ["This ", "is ", "a ", "summary."]
    for token in tokens:
        yield token


@pytest.mark.asyncio
async def test_summarize_streaming(mock_db, fake_user, auth_headers):
    """Test the summarize endpoint returns a streaming SSE response."""

    async def mock_get_ai_service():
        service = MagicMock()
        service.summarize = MagicMock(return_value=_mock_stream_iterator())
        return service

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.api.v1.ai.get_ai_service", new=mock_get_ai_service),
    ):
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/ai/summarize",
                json={"text": "Some long text to summarize."},
                headers=auth_headers,
            )

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/event-stream; charset=utf-8"

        body = response.text
        assert "event: token" in body
        assert "event: done" in body
        assert '"delta"' in body


@pytest.mark.asyncio
async def test_summarize_with_node_id(mock_db, fake_user, auth_headers):
    """Test summarize endpoint fetches node content when node_id is provided."""
    node_id = uuid.uuid4()
    fake_node = MagicMock()
    fake_node.content = "Node content to summarize"
    fake_node.title = "Node Title"

    async def mock_get_ai_service():
        service = MagicMock()
        service.summarize = MagicMock(return_value=_mock_stream_iterator())
        return service

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.api.v1.ai.get_ai_service", new=mock_get_ai_service),
        patch(
            "app.api.v1.ai.get_node_by_id", new_callable=AsyncMock
        ) as mock_get_node,
    ):
        mock_get_user.return_value = fake_user
        mock_get_node.return_value = fake_node

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/ai/summarize",
                json={"node_id": str(node_id)},
                headers=auth_headers,
            )

        assert response.status_code == 200
        assert "event: token" in response.text


@pytest.mark.asyncio
async def test_tags_endpoint(mock_db, fake_user, auth_headers, mock_llm_response):
    """Test the tags endpoint returns a JSON array of tags."""
    mock_llm_response.content = '["python", "fastapi", "testing"]'

    async def mock_get_ai_service():
        service = MagicMock()
        service.generate_tags = AsyncMock(return_value=["python", "fastapi", "testing"])
        return service

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.api.v1.ai.get_ai_service", new=mock_get_ai_service),
    ):
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/ai/tags",
                json={"title": "Test Title", "content": "Some content about Python and FastAPI."},
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert "tags" in data
        assert data["tags"] == ["python", "fastapi", "testing"]


@pytest.mark.asyncio
async def test_providers_endpoint(mock_db, fake_user, auth_headers):
    """Test the providers endpoint returns health info."""

    async def mock_get_ai_service():
        service = MagicMock()
        router_mock = MagicMock()
        router_mock.get_healthy_providers = AsyncMock(
            return_value={"cerebras": True, "groq": True, "gemini": False}
        )
        service.router = router_mock
        return service

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.api.v1.ai.get_ai_service", new=mock_get_ai_service),
    ):
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/ai/providers",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert "providers" in data
        assert len(data["providers"]) == 3

        # Check specific provider statuses
        providers_by_name = {p["name"]: p for p in data["providers"]}
        assert providers_by_name["cerebras"]["healthy"] is True
        assert providers_by_name["groq"]["healthy"] is True
        assert providers_by_name["gemini"]["healthy"] is False


@pytest.mark.asyncio
async def test_fallback_when_primary_fails(mock_db, fake_user, auth_headers):
    """Test that the router falls through when the primary provider fails."""
    from app.services.llm.router import LLMRouter

    mock_provider_1 = MagicMock()
    mock_provider_1.chat = AsyncMock(side_effect=RuntimeError("Provider 1 down"))

    mock_provider_2 = MagicMock()
    mock_provider_2.chat = AsyncMock(
        return_value=LLMResponse(
            content="Fallback response",
            provider="groq",
            model="llama-3.3-70b-versatile",
            tokens_in=10,
            tokens_out=5,
            latency_ms=100.0,
        )
    )

    router = LLMRouter(
        providers={"cerebras": mock_provider_1, "groq": mock_provider_2},
        order=["cerebras", "groq"],
    )

    messages = [{"role": "user", "content": "Hello"}]
    result = await router.chat(messages)

    assert result.content == "Fallback response"
    assert result.provider == "groq"
    mock_provider_1.chat.assert_called_once()
    mock_provider_2.chat.assert_called_once()


@pytest.mark.asyncio
async def test_all_providers_fail():
    """Test that RuntimeError is raised when all providers fail."""
    from app.services.llm.router import LLMRouter

    mock_provider = MagicMock()
    mock_provider.chat = AsyncMock(side_effect=RuntimeError("Down"))

    router = LLMRouter(providers={"cerebras": mock_provider}, order=["cerebras"])

    messages = [{"role": "user", "content": "Hello"}]
    with pytest.raises(RuntimeError, match="All providers failed"):
        await router.chat(messages)


@pytest.mark.asyncio
async def test_unauthenticated_access(mock_db):
    """Test that unauthenticated requests return 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/ai/summarize",
            json={"text": "Some text"},
        )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_redis_cache_graceful_failure():
    """Test that Redis cache operations never crash the app."""
    from app.services.llm.cache import RedisCache

    # Create a cache with a mock Redis that always raises
    mock_redis = MagicMock()
    mock_redis.get = AsyncMock(side_effect=ConnectionError("Redis down"))
    mock_redis.set = AsyncMock(side_effect=ConnectionError("Redis down"))

    cache = RedisCache(mock_redis)

    # These should not raise
    result = await cache.get("some-key")
    assert result is None

    await cache.set("some-key", "some-value", ttl=60)
    # No exception means success


@pytest.mark.asyncio
async def test_summarize_no_text_or_node(mock_db, fake_user, auth_headers):
    """Test that summarize returns 422 when neither text nor node_id is provided."""
    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/ai/summarize",
                json={},
                headers=auth_headers,
            )

        assert response.status_code == 422
