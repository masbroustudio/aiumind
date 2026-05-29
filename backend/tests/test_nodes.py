import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
from app.models.node import Node
from app.models.user import User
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


def _make_fake_node(
    user_id: uuid.UUID,
    node_id: uuid.UUID | None = None,
    title: str = "Test Node",
    node_type: str = "note",
    tags: list[str] | None = None,
) -> Node:
    node = MagicMock(spec=Node)
    node.id = node_id or uuid.uuid4()
    node.user_id = user_id
    node.title = title
    node.content = None
    node.node_type = node_type
    node.tags = tags or []
    node.meta = None
    node.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    node.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    return node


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
async def test_create_node(mock_db, fake_user, auth_headers):
    fake_node = _make_fake_node(fake_user.id, title="My Node", node_type="note")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.create_node", new_callable=AsyncMock) as mock_create,
    ):
        mock_get_user.return_value = fake_user
        mock_create.return_value = fake_node

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/nodes",
                json={"title": "My Node", "node_type": "note"},
                headers=auth_headers,
            )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "My Node"
        assert data["node_type"] == "note"


@pytest.mark.asyncio
async def test_create_node_invalid_type(mock_db, fake_user, auth_headers):
    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/nodes",
                json={"title": "Bad Node", "node_type": "invalid_type"},
                headers=auth_headers,
            )

        assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_nodes(mock_db, fake_user, auth_headers):
    nodes = [
        _make_fake_node(fake_user.id, title="Node 1"),
        _make_fake_node(fake_user.id, title="Node 2"),
    ]

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.list_nodes", new_callable=AsyncMock) as mock_list,
        patch("app.services.node.node_repo.count_nodes", new_callable=AsyncMock) as mock_count,
    ):
        mock_get_user.return_value = fake_user
        mock_list.return_value = nodes
        mock_count.return_value = 2

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/nodes",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2
        assert data["has_more"] is False


@pytest.mark.asyncio
async def test_get_node(mock_db, fake_user, auth_headers):
    node_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id, title="Found Node")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.get_node_by_id", new_callable=AsyncMock) as mock_get,
    ):
        mock_get_user.return_value = fake_user
        mock_get.return_value = fake_node

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/nodes/{node_id}",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Found Node"


@pytest.mark.asyncio
async def test_get_node_not_found(mock_db, fake_user, auth_headers):
    node_id = uuid.uuid4()

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.get_node_by_id", new_callable=AsyncMock) as mock_get,
    ):
        mock_get_user.return_value = fake_user
        mock_get.return_value = None

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/nodes/{node_id}",
                headers=auth_headers,
            )

        assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_node(mock_db, fake_user, auth_headers):
    node_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id, title="Updated Node")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.get_node_by_id", new_callable=AsyncMock) as mock_get,
        patch("app.services.node.node_repo.update_node", new_callable=AsyncMock) as mock_update,
    ):
        mock_get_user.return_value = fake_user
        mock_get.return_value = fake_node
        fake_node.title = "Updated Node"
        mock_update.return_value = fake_node

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.patch(
                f"/api/v1/nodes/{node_id}",
                json={"title": "Updated Node"},
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Node"


@pytest.mark.asyncio
async def test_delete_node(mock_db, fake_user, auth_headers):
    node_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id)

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.get_node_by_id", new_callable=AsyncMock) as mock_get,
        patch("app.services.node.node_repo.delete_node", new_callable=AsyncMock) as mock_del,
    ):
        mock_get_user.return_value = fake_user
        mock_get.return_value = fake_node
        mock_del.return_value = None

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.delete(
                f"/api/v1/nodes/{node_id}",
                headers=auth_headers,
            )

        assert response.status_code == 204


@pytest.mark.asyncio
async def test_create_node_unauthenticated(mock_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/nodes",
            json={"title": "My Node", "node_type": "note"},
        )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_seed_demo(mock_db, fake_user, auth_headers):
    created_nodes = [
        _make_fake_node(fake_user.id, title=f"Node {i}", node_type="note")
        for i in range(8)
    ]

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.count_nodes", new_callable=AsyncMock) as mock_count,
        patch("app.services.node.node_repo.create_node", new_callable=AsyncMock) as mock_create,
        patch(
            "app.services.edge.node_repo.get_node_by_id",
            new_callable=AsyncMock,
        ) as mock_get_node,
        patch(
            "app.services.edge.edge_repo.create_edge",
            new_callable=AsyncMock,
        ) as mock_create_edge,
    ):
        mock_get_user.return_value = fake_user
        mock_count.return_value = 0
        mock_create.side_effect = created_nodes
        mock_get_node.return_value = created_nodes[0]  # Any node counts as valid

        # Mock edge creation
        from app.models.edge import Edge

        mock_edge = MagicMock(spec=Edge)
        mock_edge.id = uuid.uuid4()
        mock_create_edge.return_value = mock_edge

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/nodes/seed-demo",
                headers=auth_headers,
            )

        assert response.status_code == 201
        data = response.json()
        assert len(data) == 8


@pytest.mark.asyncio
async def test_seed_demo_already_has_nodes(mock_db, fake_user, auth_headers):
    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.count_nodes", new_callable=AsyncMock) as mock_count,
    ):
        mock_get_user.return_value = fake_user
        mock_count.return_value = 5

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/nodes/seed-demo",
                headers=auth_headers,
            )

        assert response.status_code == 409
