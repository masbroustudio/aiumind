import logging
import uuid

from sqlalchemy import select

from app.core.database import async_session
from app.models.node import Node
from app.models.node_chunk import NodeChunk
from app.repositories import node_chunk as chunk_repo
from app.services.chunking import chunk_text
from app.services.embedding import get_embedding_service

logger = logging.getLogger(__name__)


async def embed_node(node_id: uuid.UUID, user_id: uuid.UUID) -> None:
    """Background task: chunk and embed a node's content, saving to node_chunks table."""
    try:
        embedding_service = get_embedding_service()
    except Exception as e:
        logger.error(f"Failed to get embedding service: {e}")
        return

    try:
        async with async_session() as db:
            # Fetch the node
            result = await db.execute(
                select(Node).where(Node.id == node_id, Node.user_id == user_id)
            )
            node = result.scalar_one_or_none()
            if not node:
                logger.warning(f"Node {node_id} not found for embedding")
                return

            # Store updated_at to detect concurrent modifications
            node_updated_at = node.updated_at

            # Build text to embed (title + content)
            text_to_embed = node.title
            if node.content:
                text_to_embed += "\n\n" + node.content

            # Chunk the text
            chunks = chunk_text(text_to_embed)
            if not chunks:
                # Delete any existing chunks if content is now empty
                await chunk_repo.delete_chunks_by_node_id(db, node_id)
                await db.commit()
                return

            # Generate embeddings
            try:
                embeddings = await embedding_service.embed(chunks)
            except Exception as e:
                logger.error(f"Embedding failed for node {node_id}: {e}")
                return

            # Re-fetch the node to check if it was updated while we were embedding
            result = await db.execute(
                select(Node).where(Node.id == node_id, Node.user_id == user_id)
            )
            node_now = result.scalar_one_or_none()
            if not node_now:
                logger.warning(f"Node {node_id} was deleted during embedding")
                return
            if node_now.updated_at != node_updated_at:
                logger.info(
                    f"Node {node_id} was updated during embedding, aborting "
                    f"(another task will handle the newer version)"
                )
                return

            # Delete old chunks
            await chunk_repo.delete_chunks_by_node_id(db, node_id)

            # Create new chunks
            new_chunks = []
            for i, (chunk_content, embedding) in enumerate(zip(chunks, embeddings)):
                token_count = len(chunk_content.split())
                new_chunks.append(
                    NodeChunk(
                        node_id=node_id,
                        user_id=user_id,
                        chunk_index=i,
                        content=chunk_content,
                        embedding=embedding,
                        token_count=token_count,
                    )
                )

            await chunk_repo.create_chunks(db, new_chunks)
            await db.commit()
            logger.info(f"Embedded node {node_id} into {len(new_chunks)} chunks")

    except Exception as e:
        logger.error(f"Error embedding node {node_id}: {e}")


async def backfill_all_nodes(user_id: uuid.UUID) -> None:
    """Process all nodes for a user, generating embeddings for each."""
    async with async_session() as db:
        result = await db.execute(
            select(Node.id).where(Node.user_id == user_id)
        )
        node_ids = [row[0] for row in result.fetchall()]

    for nid in node_ids:
        await embed_node(nid, user_id)
