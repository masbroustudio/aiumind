from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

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
