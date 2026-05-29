from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.v1.health import _get_db_optional
from app.main import app


def _mock_db_session():
    """Create a mock async database session."""
    session = AsyncMock()
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.flush = AsyncMock()
    return session


@pytest.fixture
def mock_db():
    session = _mock_db_session()

    async def override_get_db_optional():
        yield session

    app.dependency_overrides[_get_db_optional] = override_get_db_optional
    yield session
    app.dependency_overrides.pop(_get_db_optional, None)


@pytest.mark.asyncio
async def test_security_headers_present(mock_db):
    """Security headers are added to all responses."""
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert response.headers["Permissions-Policy"] == "camera=(), microphone=(), geolocation=()"
    assert "X-Request-ID" in response.headers


@pytest.mark.asyncio
async def test_request_id_generated_when_not_provided(mock_db):
    """X-Request-ID is generated if not in the request."""
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

    request_id = response.headers.get("X-Request-ID")
    assert request_id is not None
    assert len(request_id) == 36  # UUID4 format


@pytest.mark.asyncio
async def test_request_id_echoed_when_provided(mock_db):
    """X-Request-ID from request is echoed back in response."""
    custom_id = "my-custom-request-id-123"
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health", headers={"X-Request-ID": custom_id})

    assert response.headers["X-Request-ID"] == custom_id


@pytest.mark.asyncio
async def test_health_endpoint_structured_response(mock_db):
    """Health endpoint returns structured response with checks field."""
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "checks" in data
    assert data["checks"]["db"] == "ok"
    assert data["checks"]["redis"] == "ok"
    assert data["app_name"] == "aiumind"
    assert data["version"] == "0.1.0"


@pytest.mark.asyncio
async def test_health_degraded_when_redis_fails(mock_db):
    """Health returns degraded status when Redis check fails."""
    with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="error"):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

    data = response.json()
    assert data["status"] == "degraded"
    assert data["checks"]["redis"] == "error"
    assert data["checks"]["db"] == "ok"


@pytest.mark.asyncio
async def test_rate_limit_returns_429(mock_db):
    """Rate limiter returns 429 with Retry-After header when limit is exceeded."""
    from slowapi import Limiter

    from app.middleware.rate_limit import _get_client_ip, limiter

    # Create a fresh limiter with a very low limit for testing
    test_limiter = Limiter(
        key_func=_get_client_ip,
        default_limits=["2/minute"],
    )

    # Replace the app's limiter with our test limiter
    app.state.limiter = test_limiter

    try:
        with patch("app.api.v1.health._check_redis", new_callable=AsyncMock, return_value="ok"):
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                # First two requests should succeed
                r1 = await client.get("/health")
                r2 = await client.get("/health")
                # Third request should be rate limited
                r3 = await client.get("/health")

        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r3.status_code == 429
        assert "Retry-After" in r3.headers
        # Verify Retry-After is a numeric value (HTTP spec compliant)
        assert r3.headers["Retry-After"] == "60"
    finally:
        # Restore original limiter
        app.state.limiter = limiter
        limiter.reset()
