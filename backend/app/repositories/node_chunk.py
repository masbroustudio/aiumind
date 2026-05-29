import uuid

from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.node_chunk import NodeChunk


async def create_chunks(db: AsyncSession, chunks: list[NodeChunk]) -> list[NodeChunk]:
    """Bulk insert node chunks."""
    for chunk in chunks:
        db.add(chunk)
    await db.flush()
    return chunks


async def delete_chunks_by_node_id(db: AsyncSession, node_id: uuid.UUID) -> None:
    """Delete all chunks for a given node."""
    await db.execute(delete(NodeChunk).where(NodeChunk.node_id == node_id))
    await db.flush()


async def get_chunks_by_node_id(db: AsyncSession, node_id: uuid.UUID) -> list[NodeChunk]:
    """Get all chunks for a given node, ordered by chunk_index."""
    result = await db.execute(
        select(NodeChunk)
        .where(NodeChunk.node_id == node_id)
        .order_by(NodeChunk.chunk_index)
    )
    return list(result.scalars().all())


async def semantic_search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query_embedding: list[float],
    limit: int = 10,
) -> list[tuple[uuid.UUID, str, float]]:
    """Search chunks by cosine similarity, returning (node_id, content, score) tuples."""
    embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"
    stmt = text("""
        SELECT node_id, content, 1 - (embedding <=> :embedding::vector) AS score
        FROM node_chunks
        WHERE user_id = :user_id AND embedding IS NOT NULL
        ORDER BY embedding <=> :embedding::vector
        LIMIT :limit
    """)
    result = await db.execute(
        stmt,
        {"user_id": user_id, "embedding": embedding_str, "limit": limit},
    )
    return [(row[0], row[1], float(row[2])) for row in result.fetchall()]
