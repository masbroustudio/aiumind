from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    return {
        "status": "ok",
        "app_name": settings.APP_NAME,
        "version": "0.1.0",
    }
