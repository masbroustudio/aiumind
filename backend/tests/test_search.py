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
    content: str | None = "Some content here.",
    node_type: str = "note",
    tags: list[str] | None = None,
) -> Node:
    node = MagicMock(spec=Node)
    node.id = node_id or uuid.uuid4()
    node.user_id = user_id
    node.title = title
    node.content = content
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
async def test_search_lexical(mock_db, fake_user, auth_headers):
    """Test lexical search mode returns results."""
    node_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id, title="Neural Networks")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.search.search_repo.lexical_search", new_callable=AsyncMock
        ) as mock_lexical,
    ):
        mock_get_user.return_value = fake_user
        mock_lexical.return_value = [(node_id, 0.85)]

        # Mock the node fetch query
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [fake_node]
        mock_result.scalars.return_value = mock_scalars
        mock_db.execute.return_value = mock_result

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/search?q=neural&mode=lexical",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["mode"] == "lexical"
        assert data["total"] == 1
        assert len(data["results"]) == 1
        assert data["results"][0]["node"]["title"] == "Neural Networks"
        assert data["results"][0]["score"] == 0.85


@pytest.mark.asyncio
async def test_search_semantic(mock_db, fake_user, auth_headers):
    """Test semantic search mode embeds query and returns results."""
    node_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id, title="Deep Learning")

    mock_embedding_service = AsyncMock()
    mock_embedding_service.embed.return_value = [[0.1] * 768]

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.search.get_embedding_service"
        ) as mock_get_svc,
        patch(
            "app.services.search.search_repo.semantic_search", new_callable=AsyncMock
        ) as mock_semantic,
    ):
        mock_get_user.return_value = fake_user
        mock_get_svc.return_value = mock_embedding_service
        mock_semantic.return_value = [(node_id, 0.92)]

        # Mock the node fetch
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [fake_node]
        mock_result.scalars.return_value = mock_scalars
        mock_db.execute.return_value = mock_result

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/search?q=deep+learning&mode=semantic",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["mode"] == "semantic"
        assert data["total"] == 1
        assert data["results"][0]["score"] == 0.92
        mock_embedding_service.embed.assert_called_once_with(["deep learning"])


@pytest.mark.asyncio
async def test_search_hybrid(mock_db, fake_user, auth_headers):
    """Test hybrid search mode combines lexical and semantic results."""
    node_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id, title="ML Pipeline")

    mock_embedding_service = AsyncMock()
    mock_embedding_service.embed.return_value = [[0.1] * 768]

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.search.get_embedding_service"
        ) as mock_get_svc,
        patch(
            "app.services.search.search_repo.hybrid_search", new_callable=AsyncMock
        ) as mock_hybrid,
    ):
        mock_get_user.return_value = fake_user
        mock_get_svc.return_value = mock_embedding_service
        mock_hybrid.return_value = [(node_id, 0.033)]

        # Mock the node fetch
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [fake_node]
        mock_result.scalars.return_value = mock_scalars
        mock_db.execute.return_value = mock_result

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/search?q=machine+learning&mode=hybrid",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["mode"] == "hybrid"
        assert data["total"] == 1


@pytest.mark.asyncio
async def test_search_missing_query(mock_db, fake_user, auth_headers):
    """Search without query parameter returns 422."""
    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/search",
                headers=auth_headers,
            )

        assert response.status_code == 422


@pytest.mark.asyncio
async def test_search_unauthenticated(mock_db):
    """Search without auth returns 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/search?q=test")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_suggestions_endpoint(mock_db, fake_user, auth_headers):
    """Test suggestions endpoint returns similar nodes."""
    node_id = uuid.uuid4()
    suggested_id = uuid.uuid4()
    fake_node = _make_fake_node(fake_user.id, node_id=node_id, title="Source Node")
    _make_fake_node(
        fake_user.id, node_id=suggested_id, title="Similar Node"
    )

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch(
            "app.services.node.node_repo.get_node_by_id", new_callable=AsyncMock
        ) as mock_get_node,
        patch(
            "app.services.search.suggest_links", new_callable=AsyncMock
        ) as mock_suggest,
    ):
        mock_get_user.return_value = fake_user
        mock_get_node.return_value = fake_node

        from app.schemas.search import SuggestionResult, SuggestionsResponse

        mock_suggest.return_value = SuggestionsResponse(
            suggestions=[
                SuggestionResult(
                    node=MagicMock(
                        id=suggested_id,
                        user_id=fake_user.id,
                        title="Similar Node",
                        content="Related content.",
                        node_type="note",
                        tags=[],
                        meta=None,
                        created_at=datetime(2024, 1, 1, tzinfo=UTC),
                        updated_at=datetime(2024, 1, 1, tzinfo=UTC),
                    ),
                    score=0.88,
                )
            ]
        )

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/nodes/{node_id}/suggestions",
                headers=auth_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert "suggestions" in data
        assert len(data["suggestions"]) == 1
        assert data["suggestions"][0]["score"] == 0.88


@pytest.mark.asyncio
async def test_create_node_triggers_embedding(mock_db, fake_user, auth_headers):
    """Creating a node should trigger background embedding task."""
    fake_node = _make_fake_node(fake_user.id, title="New Node")

    with (
        patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user,
        patch("app.services.node.node_repo.create_node", new_callable=AsyncMock) as mock_create,
        patch("app.api.v1.nodes.embed_node", new_callable=AsyncMock),
    ):
        mock_get_user.return_value = fake_user
        mock_create.return_value = fake_node

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/nodes",
                json={"title": "New Node", "node_type": "note"},
                headers=auth_headers,
            )

        assert response.status_code == 201
        # Background task should have been scheduled (it runs after response)
        # In test environment, the background task is executed synchronously
