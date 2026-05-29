import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.middleware.rate_limit import get_ai_rate_limit, limiter
from app.models.user import User
from app.repositories.node import get_node_by_id
from app.schemas.ai import (
    ProvidersResponse,
    ProviderStatus,
    SummarizeRequest,
    TagsRequest,
    TagsResponse,
)
from app.services.ai import get_ai_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/summarize")
@limiter.limit(get_ai_rate_limit())
async def summarize(
    request: Request,
    body: SummarizeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Summarize text or a node's content. Returns SSE stream."""
    text = body.text

    if body.node_id and not text:
        node = await get_node_by_id(db, body.node_id, current_user.id)
        if not node:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Node not found",
            )
        text = node.content or node.title

    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No text to summarize",
        )

    ai_service = await get_ai_service()

    async def event_stream():
        try:
            full_content: list[str] = []
            async for token in ai_service.summarize(
                text=text,
                user_id=current_user.id,
                db=db,
                preferred_provider=None,
            ):
                full_content.append(token)
                yield f"event: token\ndata: {json.dumps({'delta': token})}\n\n"

            # Final done event with metadata
            yield f"event: done\ndata: {json.dumps({'length': len(''.join(full_content))})}\n\n"
        except RuntimeError as e:
            logger.error(f"Summarize failed: {e}")
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/tags", response_model=TagsResponse)
@limiter.limit(get_ai_rate_limit())
async def generate_tags(
    request: Request,
    body: TagsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate tags for content."""
    ai_service = await get_ai_service()

    tags = await ai_service.generate_tags(
        title=body.title,
        content=body.content,
        user_id=current_user.id,
        db=db,
        preferred_provider=None,
    )

    return TagsResponse(tags=tags)


@router.get("/providers", response_model=ProvidersResponse)
@limiter.limit(get_ai_rate_limit())
async def list_providers(
    request: Request,
    current_user: User = Depends(get_current_user),
):
    """Get health status of all configured AI providers."""
    ai_service = await get_ai_service()
    health = await ai_service.router.get_healthy_providers()

    model_map = {
        "cerebras": settings.CEREBRAS_MODEL,
        "groq": settings.GROQ_MODEL,
        "gemini": settings.GEMINI_MODEL,
    }

    providers = [
        ProviderStatus(
            name=name,
            healthy=is_healthy,
            model=model_map.get(name, "unknown"),
        )
        for name, is_healthy in health.items()
    ]

    return ProvidersResponse(providers=providers)
