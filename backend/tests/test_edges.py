import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
from app.models.edge import Edge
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


def _make_fake_node(user_id: uuid.UUID, node_id: uuid.UUID | None = None) -> Node:
    node = MagicMock(spec=Node)
    node.id = node_id or uuid.uuid4()
    node.user_id = user_id
    node.title = "Test Node"
    node.content = None
    node.node_type = "note"
    node.tags = []
    node.meta = None
    node.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    node.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    return node


def _make_fake_edge(
    user_id: uuid.UUID,
    source_id: uuid.UUID,
    target_id: uuid.UUID,
    edge_id: uuid.UUID | None = None,
    relation: str = "related",
) -> Edge:
    edge = MagicMock(spec=Edge)
    edge.id = edge_id or uuid.uuid4()
    edge.user_id = user_id
    edge.source_id = source_id
    edge.target_id = target_id
    edge.relation = relation
    edge.meta = None
    edge.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    return edge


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
async def test_create_edge(mock_db, fake_user, auth_headers):
    source_id = uuid.uuid4()
    target_id = uuid.uuid4()
    fake_source = _make_fake_node(fake_user.id, node_id=source_id)
    fake_target = _make_fake_node(fake_user.id, node_id=target_id)
    fake_edge = _make_fake_edge(fake_user.id, source_id, target_id, relation="cites")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.edge.node_repo.get_node_by_id",
            new_callable=AsyncMock,
        ) as mock_get_node,
        patch("app.services.edge.edge_repo.create_edge", new_callable=AsyncMock) as mock_create,
    ):
        mock_get_user.return_value = fake_user
        mock_get_node.side_effect = [fake_source, fake_target]
        mock_create.return_value = fake_edge

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/edges",
                json={
                    "source_id": str(source_id),
                    "target_id": str(target_id),
                    "relation": "cites",
                },
                headers=auth_headers,
            )

        assert response.status_code == 201
        data = response.json()
        assert data["relation"] == "cites"
        assert data["source_id"] == str(source_id)
        assert data["target_id"] == str(target_id)


@pytest.mark.asyncio
async def test_create_edge_self_edge(mock_db, fake_user, auth_headers):
    node_id = uuid.uuid4()

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/edges",
                json={
                    "source_id": str(node_id),
                    "target_id": str(node_id),
                    "relation": "related",
                },
                headers=auth_headers,
            )

        assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_edge_source_not_found(mock_db, fake_user, auth_headers):
    source_id = uuid.uuid4()
    target_id = uuid.uuid4()

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.edge.node_repo.get_node_by_id",
            new_callable=AsyncMock,
        ) as mock_get_node,
    ):
        mock_get_user.return_value = fake_user
        mock_get_node.return_value = None  # Source not found

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/edges",
                json={
                    "source_id": str(source_id),
                    "target_id": str(target_id),
                    "relation": "related",
                },
                headers=auth_headers,
            )

        assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_edges(mock_db, fake_user, auth_headers):
    source_id = uuid.uuid4()
    target_id = uuid.uuid4()
    edges = [_make_fake_edge(fake_user.id, source_id, target_id)]

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.edge.edge_repo.list_edges_for_user",
            new_callable=AsyncMock,
        ) as mock_list,
        patch(
            "app.services.edge.edge_repo.count_edges_for_user",
            new_callable=AsyncMock,
        ) as mock_count,
    ):
        mock_get_user.return_value = fake_user
        mock_list.return_value = edges
        mock_count.return_value = 1

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/edges",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["has_more"] is False


@pytest.mark.asyncio
async def test_delete_edge(mock_db, fake_user, auth_headers):
    edge_id = uuid.uuid4()
    fake_edge = _make_fake_edge(fake_user.id, uuid.uuid4(), uuid.uuid4(), edge_id=edge_id)

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.edge.edge_repo.get_edge_by_id", new_callable=AsyncMock) as mock_get,
        patch("app.services.edge.edge_repo.delete_edge", new_callable=AsyncMock) as mock_del,
    ):
        mock_get_user.return_value = fake_user
        mock_get.return_value = fake_edge
        mock_del.return_value = None

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.delete(
                f"/api/v1/edges/{edge_id}",
                headers=auth_headers,
            )

        assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_edge_not_found(mock_db, fake_user, auth_headers):
    edge_id = uuid.uuid4()

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.edge.edge_repo.get_edge_by_id", new_callable=AsyncMock) as mock_get,
    ):
        mock_get_user.return_value = fake_user
        mock_get.return_value = None

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.delete(
                f"/api/v1/edges/{edge_id}",
                headers=auth_headers,
            )

        assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_graph(mock_db, fake_user, auth_headers):
    graph_data = {
        "nodes": [
            {
                "id": str(uuid.uuid4()), "label": "Node 1",
                "type": "note", "tags": [], "degree": 1,
            },
            {
                "id": str(uuid.uuid4()), "label": "Node 2",
                "type": "research", "tags": ["ai"], "degree": 1,
            },
        ],
        "edges": [
            {
                "id": str(uuid.uuid4()), "source": "abc",
                "target": "def", "relation": "related",
            },
        ],
    }

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.edge.edge_repo.get_graph_data", new_callable=AsyncMock) as mock_graph,
    ):
        mock_get_user.return_value = fake_user
        mock_graph.return_value = graph_data

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/graph",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert "nodes" in data
        assert "edges" in data
        assert len(data["nodes"]) == 2
        assert len(data["edges"]) == 1


@pytest.mark.asyncio
async def test_create_edge_unauthenticated(mock_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/edges",
            json={
                "source_id": str(uuid.uuid4()),
                "target_id": str(uuid.uuid4()),
                "relation": "related",
            },
        )

    assert response.status_code == 401
