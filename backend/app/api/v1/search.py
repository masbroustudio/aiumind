from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.search import SearchResponse
from app.services import search as search_service

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
async def search_nodes(
    q: str = Query(..., min_length=1, description="Search query"),
    mode: Annotated[str, Query(description="Search mode: hybrid, lexical, semantic")] = "hybrid",
    type: str | None = Query(default=None, description="Filter by node type"),
    tags: Annotated[list[str] | None, Query(description="Filter by tags")] = None,
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchResponse:
    """Search nodes using lexical, semantic, or hybrid mode."""
    return await search_service.search(
        db=db,
        user_id=current_user.id,
        query=q,
        mode=mode,
        node_type=type,
        tags=tags,
        limit=limit,
    )
