import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_db
from app.main import app
from app.models.user import User
from app.services.auth import AuthService


def _make_fake_user(
    user_id: uuid.UUID | None = None,
    email: str = "test@example.com",
    name: str | None = "Test User",
    password: str = "securepassword123",
) -> User:
    """Create a fake User object for testing."""
    user = MagicMock(spec=User)
    user.id = user_id or uuid.uuid4()
    user.email = email
    user.name = name
    user.avatar_url = None
    user.role = "user"
    user.is_active = True
    user.is_verified = False
    user.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    user.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    user.password_hash = AuthService.hash_password(password)
    return user


def _mock_db_session():
    """Create a mock async database session."""
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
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


@pytest.mark.asyncio
async def test_register_success(mock_db, fake_user):
    with patch("app.api.v1.auth.get_user_by_email", new_callable=AsyncMock) as mock_get_email, \
         patch("app.api.v1.auth.create_user", new_callable=AsyncMock) as mock_create:
        mock_get_email.return_value = None
        mock_create.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "securepassword123",
                    "name": "Test User",
                },
            )

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["name"] == "Test User"
        assert data["role"] == "user"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies


@pytest.mark.asyncio
async def test_register_duplicate_email(mock_db, fake_user):
    with patch("app.api.v1.auth.get_user_by_email", new_callable=AsyncMock) as mock_get_email:
        mock_get_email.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "securepassword123",
                    "name": "Test User",
                },
            )

        assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_success(mock_db, fake_user):
    with patch("app.api.v1.auth.get_user_by_email", new_callable=AsyncMock) as mock_get_email:
        mock_get_email.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "securepassword123",
                },
            )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies


@pytest.mark.asyncio
async def test_login_wrong_password(mock_db, fake_user):
    with patch("app.api.v1.auth.get_user_by_email", new_callable=AsyncMock) as mock_get_email:
        mock_get_email.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "wrongpassword123",
                },
            )

        assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_authenticated(mock_db, fake_user):
    access_token = AuthService.create_access_token(str(fake_user.id))

    with patch("app.api.deps.get_user_by_id", new_callable=AsyncMock) as mock_get_id:
        mock_get_id.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/auth/me",
                cookies={"access_token": access_token},
            )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_me_unauthenticated(mock_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/auth/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_success(mock_db, fake_user):
    refresh_token = AuthService.create_refresh_token(str(fake_user.id))

    # Mock the DB execute to return a fake refresh token row
    mock_rt = MagicMock()
    mock_rt.id = uuid.uuid4()
    mock_rt.user_id = fake_user.id
    mock_rt.token_hash = AuthService.hash_refresh_token(refresh_token)
    mock_rt.revoked_at = None

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_rt
    mock_db.execute.return_value = mock_result

    with patch("app.services.user.get_user_by_id", new_callable=AsyncMock) as mock_get_id:
        mock_get_id.return_value = fake_user

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/refresh",
                cookies={"refresh_token": refresh_token},
            )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies


@pytest.mark.asyncio
async def test_logout(mock_db):
    refresh_token = AuthService.create_refresh_token(str(uuid.uuid4()))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/auth/logout",
            cookies={"refresh_token": refresh_token},
        )

    assert response.status_code == 204
    # Verify cookies are cleared (delete_cookie sets max_age=0 and empty value)
    cookie_headers = response.headers.get_list("set-cookie")
    access_cleared = any("access_token" in h and "Max-Age=0" in h for h in cookie_headers)
    refresh_cleared = any("refresh_token" in h and "Max-Age=0" in h for h in cookie_headers)
    assert access_cleared
    assert refresh_cleared
