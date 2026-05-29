from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.chat_message import ChatMessage
from app.models.chat_thread import ChatThread
from app.models.edge import Edge
from app.models.node import Node
from app.models.node_chunk import NodeChunk
from app.models.user import User
from app.models.user_settings import UserSettings
from app.schemas.settings import (
    ExportDataResponse,
    ExportEdgeData,
    ExportMessageData,
    ExportNodeData,
    ExportThreadData,
    UserSettingsResponse,
    UserSettingsUpdate,
)

router = APIRouter()


@router.get("/me/settings", response_model=UserSettingsResponse)
async def get_user_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(UserSettings).where(UserSettings.user_id == current_user.id)
    )
    settings = result.scalar_one_or_none()
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User settings not found",
        )
    return settings


@router.patch("/me/settings", response_model=UserSettingsResponse)
async def update_user_settings(
    body: UserSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(UserSettings).where(UserSettings.user_id == current_user.id)
    )
    settings = result.scalar_one_or_none()
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User settings not found",
        )

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(settings, field, value)

    await db.commit()
    await db.refresh(settings)
    return settings


@router.get("/me/export", response_model=ExportDataResponse)
async def export_user_data(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = current_user.id

    # Nodes
    result = await db.execute(select(Node).where(Node.user_id == user_id))
    nodes = result.scalars().all()

    # Edges
    result = await db.execute(select(Edge).where(Edge.user_id == user_id))
    edges = result.scalars().all()

    # Chat threads
    result = await db.execute(select(ChatThread).where(ChatThread.user_id == user_id))
    threads = result.scalars().all()

    # Chat messages (via threads)
    thread_ids = [t.id for t in threads]
    messages = []
    if thread_ids:
        result = await db.execute(
            select(ChatMessage).where(ChatMessage.thread_id.in_(thread_ids))
        )
        messages = result.scalars().all()

    return ExportDataResponse(
        user_id=user_id,
        exported_at=datetime.now(UTC),
        nodes=[ExportNodeData.model_validate(n) for n in nodes],
        edges=[ExportEdgeData.model_validate(e) for e in edges],
        chat_threads=[ExportThreadData.model_validate(t) for t in threads],
        chat_messages=[ExportMessageData.model_validate(m) for m in messages],
    )


@router.delete("/me/data", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_data(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = current_user.id

    # Delete node chunks
    await db.execute(delete(NodeChunk).where(NodeChunk.user_id == user_id))

    # Delete edges
    await db.execute(delete(Edge).where(Edge.user_id == user_id))

    # Delete nodes
    await db.execute(delete(Node).where(Node.user_id == user_id))

    # Delete chat messages (via threads)
    thread_result = await db.execute(
        select(ChatThread.id).where(ChatThread.user_id == user_id)
    )
    thread_ids = [row[0] for row in thread_result.all()]
    if thread_ids:
        await db.execute(
            delete(ChatMessage).where(ChatMessage.thread_id.in_(thread_ids))
        )

    # Delete chat threads
    await db.execute(delete(ChatThread).where(ChatThread.user_id == user_id))

    await db.commit()
