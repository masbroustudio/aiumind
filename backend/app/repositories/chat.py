import uuid

import sqlalchemy as sa
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_message import ChatMessage
from app.models.chat_thread import ChatThread


async def create_thread(
    db: AsyncSession, user_id: uuid.UUID, title: str = "New chat"
) -> ChatThread:
    """Create a new chat thread."""
    thread = ChatThread(user_id=user_id, title=title)
    db.add(thread)
    await db.flush()
    await db.refresh(thread)
    return thread


async def get_threads(db: AsyncSession, user_id: uuid.UUID) -> list[ChatThread]:
    """List all threads for a user, ordered by most recent first."""
    result = await db.execute(
        select(ChatThread)
        .where(ChatThread.user_id == user_id)
        .order_by(ChatThread.updated_at.desc())
    )
    return list(result.scalars().all())


async def get_thread_by_id(
    db: AsyncSession, thread_id: uuid.UUID, user_id: uuid.UUID
) -> ChatThread | None:
    """Get a thread by ID, ensuring it belongs to the user."""
    result = await db.execute(
        select(ChatThread).where(
            ChatThread.id == thread_id, ChatThread.user_id == user_id
        )
    )
    return result.scalar_one_or_none()


async def delete_thread(
    db: AsyncSession, thread_id: uuid.UUID, user_id: uuid.UUID
) -> bool:
    """Delete a thread. Returns True if deleted, False if not found."""
    result = await db.execute(
        delete(ChatThread).where(
            ChatThread.id == thread_id, ChatThread.user_id == user_id
        )
    )
    await db.flush()
    return result.rowcount > 0


async def create_message(
    db: AsyncSession,
    thread_id: uuid.UUID,
    role: str,
    content: str,
    provider: str | None = None,
    model: str | None = None,
    cited_node_ids: list[uuid.UUID] | None = None,
    tokens_in: int | None = None,
    tokens_out: int | None = None,
) -> ChatMessage:
    """Create a chat message in a thread."""
    message = ChatMessage(
        thread_id=thread_id,
        role=role,
        content=content,
        provider=provider,
        model=model,
        cited_node_ids=cited_node_ids or [],
        tokens_in=tokens_in,
        tokens_out=tokens_out,
    )
    db.add(message)
    await db.flush()
    await db.refresh(message)
    return message


async def get_messages(
    db: AsyncSession, thread_id: uuid.UUID, limit: int = 50, offset: int = 0
) -> list[ChatMessage]:
    """Get messages for a thread, ordered by creation time."""
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.thread_id == thread_id)
        .order_by(ChatMessage.created_at.asc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_recent_messages(
    db: AsyncSession, thread_id: uuid.UUID, limit: int = 8
) -> list[ChatMessage]:
    """Get the most recent messages for conversation memory window."""
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.thread_id == thread_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(limit)
    )
    messages = list(result.scalars().all())
    # Return in chronological order
    messages.reverse()
    return messages


async def touch_thread(db: AsyncSession, thread_id: uuid.UUID) -> None:
    """Update the thread's updated_at timestamp to reflect new activity."""
    await db.execute(
        sa.update(ChatThread)
        .where(ChatThread.id == thread_id)
        .values(updated_at=sa.func.now())
    )
