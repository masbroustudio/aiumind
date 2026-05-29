import logging
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

_DEFAULT_JWT_SECRET = "change-me-please-use-a-long-random-string"

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_ENV: str = "development"
    APP_NAME: str = "aiumind"
    BACKEND_BASE_URL: str = "http://localhost:8000"
    FRONTEND_BASE_URL: str = "http://localhost:3000"
    LOG_LEVEL: str = "info"
    DATABASE_URL: str = "postgresql+asyncpg://aiumind:aiumind@localhost:5432/aiumind"
    REDIS_URL: str = "redis://:aiumind@localhost:6379/0"
    CORS_ORIGINS: str = "http://localhost:3000"

    # Auth / JWT
    JWT_SECRET: str = _DEFAULT_JWT_SECRET
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_TTL_MIN: int = 15
    REFRESH_TOKEN_TTL_DAYS: int = 14

    # Cookie
    COOKIE_DOMAIN: str = ""
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"

    # Embeddings / RAG
    EMBEDDING_PROVIDER: str = "gemini"  # gemini | local
    EMBEDDING_MODEL: str = "text-embedding-004"
    EMBEDDING_DIM: int = 768
    RAG_TOP_K: int = 8
    RAG_MIN_SCORE: float = 0.25
    CHUNK_SIZE_TOKENS: int = 600
    CHUNK_OVERLAP_TOKENS: int = 80
    GEMINI_API_KEY: str = ""

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()

# Warn if JWT_SECRET is still the default in non-development environments
if settings.JWT_SECRET == _DEFAULT_JWT_SECRET and settings.APP_ENV != "development":
    logger.warning(
        "JWT_SECRET is set to the default value. "
        "This is insecure for non-development environments. "
        "Set a strong, random JWT_SECRET via environment variable."
    )
