from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.v1.health import _get_db_optional
from app.main import app


def _mock_db_session():
    """Create a mock async database session."""
    session = AsyncMock()
    session.execute = AsyncMock()
    return session


@pytest.fixture
def mock_db():
    session = _mock_db_session()

    async def override_get_db_optional():
        yield session

    app.dependency_overrides[_get_db_optional] = override_get_db_optional
    yield session
    app.dependency_overrides.pop(_get_db_optional, None)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.asyncio
async def test_health_endpoint(mock_db):
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app_name"] == "aiumind"
    assert data["version"] == "0.1.0"
    assert data["checks"]["db"] == "ok"
    assert data["checks"]["redis"] == "ok"


@pytest.mark.asyncio
async def test_health_endpoint_api_prefix(mock_db):
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
