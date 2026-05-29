import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
from app.models.user import User
from app.services.ai import reset_ai_service
from app.services.chat import reset_chat_service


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


def _make_fake_thread(user_id: uuid.UUID, thread_id: uuid.UUID | None = None):
    thread = MagicMock()
    thread.id = thread_id or uuid.uuid4()
    thread.user_id = user_id
    thread.title = "Test thread"
    thread.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    thread.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    return thread


def _make_fake_message(
    thread_id: uuid.UUID,
    role: str = "user",
    content: str = "Hello",
    msg_id: uuid.UUID | None = None,
):
    msg = MagicMock()
    msg.id = msg_id or uuid.uuid4()
    msg.thread_id = thread_id
    msg.role = role
    msg.content = content
    msg.provider = "cerebras" if role == "assistant" else None
    msg.model = "llama-3.3-70b" if role == "assistant" else None
    msg.cited_node_ids = []
    msg.tokens_in = 10 if role == "assistant" else None
    msg.tokens_out = 5 if role == "assistant" else None
    msg.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    return msg


@pytest.fixture(autouse=True)
def _reset_services():
    """Reset service singletons before each test."""
    reset_ai_service()
    reset_chat_service()
    yield
    reset_ai_service()
    reset_chat_service()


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
    from app.services.auth import AuthService

    token = AuthService.create_access_token(str(fake_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_thread(mock_db, fake_user, auth_headers):
    """Test creating a new chat thread."""
    thread_id = uuid.uuid4()
    fake_thread = _make_fake_thread(fake_user.id, thread_id)

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.api.v1.chat.chat_repo.create_thread", new_callable=AsyncMock
        ) as mock_create,
    ):
        mock_get_user.return_value = fake_user
        mock_create.return_value = fake_thread

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/chat/threads",
                json={"title": "My thread"},
                headers=auth_headers,
            )

        assert response.status_code == 201
        data = response.json()
        assert data["id"] == str(thread_id)
        assert data["title"] == "Test thread"


@pytest.mark.asyncio
async def test_list_threads(mock_db, fake_user, auth_headers):
    """Test listing chat threads."""
    thread1 = _make_fake_thread(fake_user.id)
    thread2 = _make_fake_thread(fake_user.id)

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.api.v1.chat.chat_repo.get_threads", new_callable=AsyncMock
        ) as mock_list,
    ):
        mock_get_user.return_value = fake_user
        mock_list.return_value = [thread1, thread2]

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/chat/threads",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert "threads" in data
        assert len(data["threads"]) == 2


@pytest.mark.asyncio
async def test_get_thread_with_messages(mock_db, fake_user, auth_headers):
    """Test getting a thread with its messages."""
    thread_id = uuid.uuid4()
    fake_thread = _make_fake_thread(fake_user.id, thread_id)
    msg1 = _make_fake_message(thread_id, role="user", content="Hello")
    msg2 = _make_fake_message(thread_id, role="assistant", content="Hi there!")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.api.v1.chat.chat_repo.get_thread_by_id", new_callable=AsyncMock
        ) as mock_get_thread,
        patch(
            "app.api.v1.chat.chat_repo.get_messages", new_callable=AsyncMock
        ) as mock_get_msgs,
    ):
        mock_get_user.return_value = fake_user
        mock_get_thread.return_value = fake_thread
        mock_get_msgs.return_value = [msg1, msg2]

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/chat/threads/{thread_id}",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["thread"]["id"] == str(thread_id)
        assert len(data["messages"]) == 2
        assert data["messages"][0]["role"] == "user"
        assert data["messages"][1]["role"] == "assistant"


@pytest.mark.asyncio
async def test_delete_thread(mock_db, fake_user, auth_headers):
    """Test deleting a thread."""
    thread_id = uuid.uuid4()

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.api.v1.chat.chat_repo.delete_thread", new_callable=AsyncMock
        ) as mock_delete,
    ):
        mock_get_user.return_value = fake_user
        mock_delete.return_value = True

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.delete(
                f"/api/v1/chat/threads/{thread_id}",
                headers=auth_headers,
            )

        assert response.status_code == 204


@pytest.mark.asyncio
async def test_chat_stream_returns_sse_events(mock_db, fake_user, auth_headers):
    """Test that the /chat/stream endpoint returns proper SSE events."""
    thread_id = uuid.uuid4()
    node_id = uuid.uuid4()

    async def mock_stream_answer(db, user_id, question, thread_id=None, preferred_provider=None):
        import json

        yield f"event: meta\ndata: {json.dumps({'thread_id': str(thread_id or uuid.uuid4()), 'provider': 'cerebras', 'model': 'llama-3.3-70b'})}\n\n"
        yield f"event: token\ndata: {json.dumps({'delta': 'Based on '})}\n\n"
        yield f"event: token\ndata: {json.dumps({'delta': 'your notes'})}\n\n"
        yield f"event: citations\ndata: {json.dumps({'node_ids': [str(node_id)]})}\n\n"
        yield f"event: done\ndata: {json.dumps({'tokens_in': 50, 'tokens_out': 10, 'latency_ms': 200})}\n\n"

    mock_chat_service = MagicMock()
    mock_chat_service.stream_answer = mock_stream_answer

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.api.v1.chat.get_chat_service", new_callable=AsyncMock
        ) as mock_get_svc,
    ):
        mock_get_user.return_value = fake_user
        mock_get_svc.return_value = mock_chat_service

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/chat/stream",
                json={"question": "What are my notes about?", "thread_id": str(thread_id)},
                headers=auth_headers,
            )

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/event-stream; charset=utf-8"

        body = response.text
        assert "event: meta" in body
        assert "event: token" in body
        assert "event: citations" in body
        assert "event: done" in body
        assert '"provider"' in body
        assert '"delta"' in body
        assert '"node_ids"' in body
        assert '"tokens_in"' in body


@pytest.mark.asyncio
async def test_chat_stream_creates_thread_if_none(mock_db, fake_user, auth_headers):
    """Test that streaming without a thread_id creates a new thread."""
    new_thread_id = uuid.uuid4()

    async def mock_stream_answer(db, user_id, question, thread_id=None, preferred_provider=None):
        import json

        # The service creates a thread and yields its ID in the meta event
        yield f"event: meta\ndata: {json.dumps({'thread_id': str(new_thread_id), 'provider': 'cerebras', 'model': 'llama-3.3-70b'})}\n\n"
        yield f"event: token\ndata: {json.dumps({'delta': 'Answer'})}\n\n"
        yield f"event: citations\ndata: {json.dumps({'node_ids': []})}\n\n"
        yield f"event: done\ndata: {json.dumps({'tokens_in': 10, 'tokens_out': 2, 'latency_ms': 100})}\n\n"

    mock_chat_service = MagicMock()
    mock_chat_service.stream_answer = mock_stream_answer

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.api.v1.chat.get_chat_service", new_callable=AsyncMock
        ) as mock_get_svc,
    ):
        mock_get_user.return_value = fake_user
        mock_get_svc.return_value = mock_chat_service

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/chat/stream",
                json={"question": "Tell me about Python"},
                headers=auth_headers,
            )

        assert response.status_code == 200
        body = response.text
        assert "event: meta" in body
        assert str(new_thread_id) in body


@pytest.mark.asyncio
async def test_unauthenticated_access_returns_401(mock_db):
    """Test that unauthenticated requests to chat endpoints return 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test threads endpoint
        response = await client.get("/api/v1/chat/threads")
        assert response.status_code == 401

        # Test stream endpoint
        response = await client.post(
            "/api/v1/chat/stream",
            json={"question": "Hello"},
        )
        assert response.status_code == 401
