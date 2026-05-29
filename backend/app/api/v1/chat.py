import logging

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories import chat as chat_repo
from app.schemas.chat import (
    ChatStreamRequest,
    MessageResponse,
    ThreadCreate,
    ThreadDetailResponse,
    ThreadListResponse,
    ThreadResponse,
)
from app.services.chat import get_chat_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/threads", response_model=ThreadListResponse)
async def list_threads(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all chat threads for the current user."""
    threads = await chat_repo.get_threads(db, current_user.id)
    return ThreadListResponse(
        threads=[
            ThreadResponse(
                id=t.id,
                title=t.title,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in threads
        ]
    )


@router.post("/threads", response_model=ThreadResponse, status_code=status.HTTP_201_CREATED)
async def create_thread(
    body: ThreadCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new chat thread."""
    title = body.title or "New chat"
    thread = await chat_repo.create_thread(db, current_user.id, title)
    await db.commit()
    return ThreadResponse(
        id=thread.id,
        title=thread.title,
        created_at=thread.created_at,
        updated_at=thread.updated_at,
    )


@router.get("/threads/{thread_id}", response_model=ThreadDetailResponse)
async def get_thread(
    thread_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a thread with its messages."""
    import uuid as _uuid

    try:
        tid = _uuid.UUID(thread_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid thread ID",
        )

    thread = await chat_repo.get_thread_by_id(db, tid, current_user.id)
    if not thread:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found",
        )

    messages = await chat_repo.get_messages(db, tid)
    return ThreadDetailResponse(
        thread=ThreadResponse(
            id=thread.id,
            title=thread.title,
            created_at=thread.created_at,
            updated_at=thread.updated_at,
        ),
        messages=[
            MessageResponse(
                id=m.id,
                thread_id=m.thread_id,
                role=m.role,
                content=m.content,
                provider=m.provider,
                model=m.model,
                cited_node_ids=m.cited_node_ids or [],
                tokens_in=m.tokens_in,
                tokens_out=m.tokens_out,
                created_at=m.created_at,
            )
            for m in messages
        ],
    )


@router.delete("/threads/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_thread(
    thread_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a chat thread."""
    import uuid as _uuid

    try:
        tid = _uuid.UUID(thread_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid thread ID",
        )

    deleted = await chat_repo.delete_thread(db, tid, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found",
        )
    await db.commit()


@router.post("/stream")
async def chat_stream(
    body: ChatStreamRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Stream a RAG chat answer via SSE."""

    # Validate thread ownership before entering the streaming generator
    # so that we can return a proper HTTP 404 instead of an SSE error event.
    if body.thread_id is not None:
        thread = await chat_repo.get_thread_by_id(db, body.thread_id, current_user.id)
        if not thread:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thread not found",
            )

    chat_service = await get_chat_service()

    async def event_stream():
        try:
            async for event in chat_service.stream_answer(
                db=db,
                user_id=current_user.id,
                question=body.question,
                thread_id=body.thread_id,
                preferred_provider=body.preferred_provider,
            ):
                yield event
        except RuntimeError as e:
            import json

            logger.error(f"Chat stream failed: {e}")
            yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
