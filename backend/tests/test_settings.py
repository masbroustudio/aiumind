import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
from app.models.user import User
from app.models.user_settings import UserSettings
from app.services.auth import AuthService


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


def _make_fake_settings(user_id: uuid.UUID) -> UserSettings:
    settings = MagicMock(spec=UserSettings)
    settings.user_id = user_id
    settings.preferred_provider = "auto"
    settings.preferred_model = None
    settings.theme = "dark"
    settings.byok_encrypted = None
    settings.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    return settings


def _mock_db_session():
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
    session.delete = AsyncMock()
    return session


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


@pytest.mark.asyncio
async def test_get_user_settings(mock_db, fake_user, auth_headers):
    """Test GET /api/v1/users/me/settings returns settings."""
    fake_settings = _make_fake_settings(fake_user.id)

    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = fake_settings
    mock_db.execute = AsyncMock(return_value=result_mock)

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/users/me/settings",
                headers=auth_headers,
            )

    assert response.status_code == 200
    data = response.json()
    assert data["preferred_provider"] == "auto"
    assert data["preferred_model"] is None
    assert data["theme"] == "dark"


@pytest.mark.asyncio
async def test_update_user_settings(mock_db, fake_user, auth_headers):
    """Test PATCH /api/v1/users/me/settings updates and returns settings."""
    fake_settings = _make_fake_settings(fake_user.id)

    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = fake_settings
    mock_db.execute = AsyncMock(return_value=result_mock)

    # After update, the mock should reflect new values
    async def mock_refresh(obj):
        obj.preferred_provider = "openai"
        obj.theme = "light"

    mock_db.refresh = AsyncMock(side_effect=mock_refresh)

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.patch(
                "/api/v1/users/me/settings",
                json={"preferred_provider": "openai", "theme": "light"},
                headers=auth_headers,
            )

    assert response.status_code == 200
    data = response.json()
    assert data["preferred_provider"] == "openai"
    assert data["theme"] == "light"


@pytest.mark.asyncio
async def test_export_user_data(mock_db, fake_user, auth_headers):
    """Test GET /api/v1/users/me/export returns user data."""
    from app.models.chat_message import ChatMessage
    from app.models.chat_thread import ChatThread
    from app.models.edge import Edge
    from app.models.node import Node

    node_id = uuid.uuid4()
    edge_id = uuid.uuid4()
    thread_id = uuid.uuid4()
    msg_id = uuid.uuid4()
    now = datetime(2024, 6, 15, 12, 0, 0, tzinfo=UTC)

    # Create mock node
    fake_node = MagicMock(spec=Node)
    fake_node.id = node_id
    fake_node.user_id = fake_user.id
    fake_node.title = "Test Node"
    fake_node.content = "Some content"
    fake_node.node_type = "note"
    fake_node.tags = ["test"]
    fake_node.meta = None
    fake_node.created_at = now
    fake_node.updated_at = now

    # Create mock edge
    fake_edge = MagicMock(spec=Edge)
    fake_edge.id = edge_id
    fake_edge.user_id = fake_user.id
    fake_edge.source_id = node_id
    fake_edge.target_id = node_id
    fake_edge.relation = "related"
    fake_edge.meta = None
    fake_edge.created_at = now

    # Create mock thread
    fake_thread = MagicMock(spec=ChatThread)
    fake_thread.id = thread_id
    fake_thread.user_id = fake_user.id
    fake_thread.title = "Test Thread"
    fake_thread.created_at = now
    fake_thread.updated_at = now

    # Create mock message
    fake_msg = MagicMock(spec=ChatMessage)
    fake_msg.id = msg_id
    fake_msg.thread_id = thread_id
    fake_msg.role = "user"
    fake_msg.content = "Hello"
    fake_msg.provider = None
    fake_msg.model = None
    fake_msg.created_at = now

    call_count = 0

    async def mock_execute(stmt):
        nonlocal call_count
        call_count += 1
        result = MagicMock()
        if call_count == 1:
            # Nodes query
            scalars = MagicMock()
            scalars.all.return_value = [fake_node]
            result.scalars.return_value = scalars
        elif call_count == 2:
            # Edges query
            scalars = MagicMock()
            scalars.all.return_value = [fake_edge]
            result.scalars.return_value = scalars
        elif call_count == 3:
            # Chat threads query
            scalars = MagicMock()
            scalars.all.return_value = [fake_thread]
            result.scalars.return_value = scalars
        else:
            # Chat messages query
            scalars = MagicMock()
            scalars.all.return_value = [fake_msg]
            result.scalars.return_value = scalars
        return result

    mock_db.execute = AsyncMock(side_effect=mock_execute)

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/users/me/export",
                headers=auth_headers,
            )

    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == str(fake_user.id)
    assert len(data["nodes"]) == 1
    assert data["nodes"][0]["title"] == "Test Node"
    assert len(data["edges"]) == 1
    assert len(data["chat_threads"]) == 1
    assert len(data["chat_messages"]) == 1


@pytest.mark.asyncio
async def test_delete_user_data(mock_db, fake_user, auth_headers):
    """Test DELETE /api/v1/users/me/data returns 204."""
    # Mock the thread query to return some thread ids
    thread_id = uuid.uuid4()
    call_count = 0

    async def mock_execute(stmt):
        nonlocal call_count
        call_count += 1
        result = MagicMock()
        # The 4th execute call is the thread IDs select
        if call_count == 4:
            result.all.return_value = [(thread_id,)]
        else:
            result.all.return_value = []
            result.scalar.return_value = 0
        return result

    mock_db.execute = AsyncMock(side_effect=mock_execute)

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.delete(
                "/api/v1/users/me/data",
                headers=auth_headers,
            )

    assert response.status_code == 204


@pytest.mark.asyncio
async def test_get_settings_unauthenticated(mock_db):
    """Test that unauthenticated requests get 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/users/me/settings")

    assert response.status_code == 401
