from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.v1.ai import router as ai_router
from app.api.v1.auth import router as auth_router
from app.api.v1.chat import router as chat_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.edges import router as edges_router
from app.api.v1.graph import router as graph_router
from app.api.v1.health import router as health_router
from app.api.v1.nodes import router as nodes_router
from app.api.v1.search import router as search_router
from app.api.v1.settings import router as settings_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.sentry import init_sentry
from app.middleware.rate_limit import limiter
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.timing import TimingMiddleware

# Initialize logging and Sentry before app creation
configure_logging()
init_sentry()

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Rate limiter state and exception handler
app.state.limiter = limiter


def _rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    retry_after = str(exc.detail.split("per")[1].strip()) if "per" in str(exc.detail) else "60"
    response = JSONResponse(
        {"error": f"Rate limit exceeded: {exc.detail}"},
        status_code=429,
    )
    response.headers["Retry-After"] = retry_after
    return response


app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Middleware (order matters: last added = first executed)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(TimingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount health at both root-level /health and under API prefix
app.include_router(health_router, tags=["system"])
app.include_router(health_router, prefix="/api/v1", tags=["system"])

# Auth endpoints
app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])

# Nodes & Edges endpoints
app.include_router(nodes_router, prefix="/api/v1/nodes", tags=["nodes"])
app.include_router(edges_router, prefix="/api/v1/edges", tags=["edges"])
app.include_router(graph_router, prefix="/api/v1", tags=["graph"])

# Search endpoints
app.include_router(search_router, prefix="/api/v1", tags=["search"])

# AI endpoints
app.include_router(ai_router, prefix="/api/v1/ai", tags=["ai"])

# Chat endpoints
app.include_router(chat_router, prefix="/api/v1/chat", tags=["chat"])

# Dashboard endpoints
app.include_router(dashboard_router, prefix="/api/v1/dashboard", tags=["dashboard"])

# User settings endpoints
app.include_router(settings_router, prefix="/api/v1/users", tags=["settings"])
