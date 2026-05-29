from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.middleware.rate_limit import get_auth_rate_limit, limiter
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services.auth import AuthService
from app.services.user import create_user, get_user_by_email

router = APIRouter()


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    domain = settings.COOKIE_DOMAIN or None
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=domain,
        path="/api",
        max_age=settings.ACCESS_TOKEN_TTL_MIN * 60,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=domain,
        path="/api/v1/auth",
        max_age=settings.REFRESH_TOKEN_TTL_DAYS * 86400,
    )


def _clear_auth_cookies(response: Response) -> None:
    domain = settings.COOKIE_DOMAIN or None
    response.delete_cookie(key="access_token", path="/api", domain=domain)
    response.delete_cookie(key="refresh_token", path="/api/v1/auth", domain=domain)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(get_auth_rate_limit())
async def register(
    request: Request,
    body: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    existing = await get_user_by_email(db, body.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    user = await create_user(db, body.email, body.password, body.name)

    user_id_str = str(user.id)
    access_token = AuthService.create_access_token(user_id_str)
    refresh_token = AuthService.create_refresh_token(user_id_str)

    token_hash = AuthService.hash_refresh_token(refresh_token)
    payload = AuthService.decode_token(refresh_token)
    rt = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=datetime.fromtimestamp(payload["exp"], tz=UTC),
    )
    db.add(rt)
    await db.commit()

    _set_auth_cookies(response, access_token, refresh_token)
    return user


@router.post("/login", response_model=UserResponse)
@limiter.limit(get_auth_rate_limit())
async def login(
    request: Request,
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    user = await get_user_by_email(db, body.email)
    if not user or not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not AuthService.verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account deactivated",
        )

    user_id_str = str(user.id)
    access_token = AuthService.create_access_token(user_id_str)
    refresh_token = AuthService.create_refresh_token(user_id_str)

    token_hash = AuthService.hash_refresh_token(refresh_token)
    payload = AuthService.decode_token(refresh_token)
    rt = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=datetime.fromtimestamp(payload["exp"], tz=UTC),
    )
    db.add(rt)
    await db.commit()

    _set_auth_cookies(response, access_token, refresh_token)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    refresh_cookie = request.cookies.get("refresh_token")
    if refresh_cookie:
        from sqlalchemy import update

        token_hash = AuthService.hash_refresh_token(refresh_cookie)
        stmt = (
            update(RefreshToken)
            .where(RefreshToken.token_hash == token_hash, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )
        await db.execute(stmt)
        await db.commit()

    domain = settings.COOKIE_DOMAIN or None
    resp = Response(status_code=status.HTTP_204_NO_CONTENT)
    resp.delete_cookie(key="access_token", path="/api", domain=domain)
    resp.delete_cookie(key="refresh_token", path="/api/v1/auth", domain=domain)
    return resp


@router.post("/refresh", response_model=UserResponse)
@limiter.limit(get_auth_rate_limit())
async def refresh(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    refresh_cookie = request.cookies.get("refresh_token")
    if not refresh_cookie:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No refresh token",
        )

    try:
        payload = AuthService.decode_token(refresh_cookie)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    from sqlalchemy import select, update

    # TODO: Use SELECT ... FOR UPDATE or token-family-based revocation to close
    # the race window where concurrent refresh requests can both pass the
    # revocation check before either commits. Acceptable for Phase 1.
    token_hash = AuthService.hash_refresh_token(refresh_cookie)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
        )
    )
    existing_rt = result.scalar_one_or_none()
    if not existing_rt:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found or already revoked",
        )

    # Revoke old token
    stmt = (
        update(RefreshToken)
        .where(RefreshToken.id == existing_rt.id)
        .values(revoked_at=datetime.now(UTC))
    )
    await db.execute(stmt)

    # Issue new token pair
    user_id_str = payload["sub"]
    from uuid import UUID

    from app.services.user import get_user_by_id

    user = await get_user_by_id(db, UUID(user_id_str))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account deactivated",
        )

    new_access = AuthService.create_access_token(user_id_str)
    new_refresh = AuthService.create_refresh_token(user_id_str)

    new_hash = AuthService.hash_refresh_token(new_refresh)
    new_payload = AuthService.decode_token(new_refresh)
    new_rt = RefreshToken(
        user_id=user.id,
        token_hash=new_hash,
        expires_at=datetime.fromtimestamp(new_payload["exp"], tz=UTC),
    )
    db.add(new_rt)
    await db.commit()

    _set_auth_cookies(response, new_access, new_refresh)
    return user


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)):
    return current_user
