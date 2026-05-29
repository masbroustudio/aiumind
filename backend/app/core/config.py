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

    # Rate limiting
    RATE_LIMIT_GLOBAL_PER_MIN: int = 100
    RATE_LIMIT_AUTH_PER_MIN: int = 10
    RATE_LIMIT_AI_PER_MIN: int = 20

    # Observability
    SENTRY_DSN: str = ""
    ENABLE_METRICS: bool = False

    # Auth / JWT
    JWT_SECRET: str = _DEFAULT_JWT_SECRET
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_TTL_MIN: int = 15
    REFRESH_TOKEN_TTL_DAYS: int = 14

    # Cookie
    COOKIE_DOMAIN: str = ""
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"

    # AI / LLM Router
    AI_PROVIDER_ORDER: str = "cerebras,groq,gemini"
    CEREBRAS_API_KEY: str = ""
    CEREBRAS_MODEL: str = "llama-4-scout-17b-16e-instruct"
    CEREBRAS_BASE_URL: str = "https://api.cerebras.ai/v1"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GEMINI_MODEL: str = "gemini-2.0-flash"
    AI_REQUEST_TIMEOUT_S: int = 30
    AI_MAX_TOKENS: int = 1024
    AI_CACHE_TTL_S: int = 3600

    # Embeddings / RAG
    EMBEDDING_PROVIDER: str = "gemini"  # gemini | local
    EMBEDDING_MODEL: str = "text-embedding-004"
    EMBEDDING_DIM: int = 768
    RAG_TOP_K: int = 8
    RAG_MIN_SCORE: float = 0.25
    CHAT_MEMORY_TURNS: int = 8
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

# EMBEDDING_DIM must match both the model output dimension and the VECTOR(N)
# column defined in the Alembic migration (003_node_chunks_table.py).
# Gemini text-embedding-004 produces 768-dim vectors.
# Local models like all-MiniLM-L6-v2 produce 384-dim vectors.
if settings.EMBEDDING_PROVIDER == "local" and settings.EMBEDDING_DIM == 768:
    logger.warning(
        "EMBEDDING_PROVIDER is 'local' but EMBEDDING_DIM is 768. "
        "Most local models (e.g. all-MiniLM-L6-v2) produce 384-dim vectors. "
        "Ensure EMBEDDING_DIM matches your model output and the VECTOR(N) column "
        "in the migration."
    )
if settings.EMBEDDING_PROVIDER == "gemini" and settings.EMBEDDING_DIM != 768:
    logger.warning(
        f"EMBEDDING_PROVIDER is 'gemini' but EMBEDDING_DIM is {settings.EMBEDDING_DIM}. "
        "Gemini text-embedding-004 produces 768-dim vectors. "
        "Ensure EMBEDDING_DIM matches the model output and the VECTOR(N) column "
        "in the migration."
    )
