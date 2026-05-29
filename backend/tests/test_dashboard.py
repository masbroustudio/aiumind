import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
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
async def test_dashboard_stats_empty(mock_db, fake_user, auth_headers):
    """Test dashboard stats returns zeros when no data exists."""
    # Mock execute to return 0 for counts, empty for type dist & recent
    call_count = 0

    async def mock_execute(stmt):
        nonlocal call_count
        call_count += 1
        result = MagicMock()
        if call_count <= 2:
            # Count queries (nodes, edges)
            result.scalar.return_value = 0
        elif call_count == 3:
            # Type distribution query
            result.all.return_value = []
        else:
            # Recent nodes query
            result.all.return_value = []
        return result

    mock_db.execute = AsyncMock(side_effect=mock_execute)

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/dashboard/stats",
                headers=auth_headers,
            )

    assert response.status_code == 200
    data = response.json()
    assert data["total_nodes"] == 0
    assert data["total_edges"] == 0
    assert data["avg_links"] == 0.0
    assert data["most_common_type"] is None
    assert data["type_distribution"] == {}
    assert data["recent_nodes"] == []


@pytest.mark.asyncio
async def test_dashboard_stats_with_data(mock_db, fake_user, auth_headers):
    """Test dashboard stats with mocked data returns correct calculations."""
    node_id_1 = uuid.uuid4()
    node_id_2 = uuid.uuid4()
    now = datetime(2024, 6, 15, 12, 0, 0, tzinfo=UTC)

    call_count = 0

    async def mock_execute(stmt):
        nonlocal call_count
        call_count += 1
        result = MagicMock()
        if call_count == 1:
            # Count nodes
            result.scalar.return_value = 5
        elif call_count == 2:
            # Count edges
            result.scalar.return_value = 4
        elif call_count == 3:
            # Type distribution
            result.all.return_value = [("note", 3), ("research", 2)]
        else:
            # Recent nodes
            result.all.return_value = [
                (node_id_1, "Node A", "note", now),
                (node_id_2, "Node B", "research", now),
            ]
        return result

    mock_db.execute = AsyncMock(side_effect=mock_execute)

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_user:
        mock_get_user.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/dashboard/stats",
                headers=auth_headers,
            )

    assert response.status_code == 200
    data = response.json()
    assert data["total_nodes"] == 5
    assert data["total_edges"] == 4
    # avg_links = (4 * 2) / 5 = 1.6
    assert data["avg_links"] == 1.6
    assert data["most_common_type"] == "note"
    assert data["type_distribution"] == {"note": 3, "research": 2}
    assert len(data["recent_nodes"]) == 2
    assert data["recent_nodes"][0]["title"] == "Node A"
    assert data["recent_nodes"][1]["title"] == "Node B"


@pytest.mark.asyncio
async def test_dashboard_stats_unauthenticated(mock_db):
    """Test that unauthenticated requests get 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/dashboard/stats")

    assert response.status_code == 401
