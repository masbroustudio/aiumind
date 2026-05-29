import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.edge import Edge
from app.models.node import Node
from app.repositories import search as search_repo
from app.schemas.node import NodeResponse
from app.schemas.search import (
    SearchResponse,
    SearchResult,
    SuggestionResult,
    SuggestionsResponse,
)
from app.services.embedding import get_embedding_service


def _extract_snippet(content: str | None, max_length: int = 200) -> str | None:
    """Extract a snippet from content."""
    if not content:
        return None
    if len(content) <= max_length:
        return content
    return content[:max_length] + "..."


async def search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    mode: str = "hybrid",
    node_type: str | None = None,
    tags: list[str] | None = None,
    limit: int = 10,
) -> SearchResponse:
    """Execute search with the specified mode.

    Modes:
        - lexical: Full-text search only using ts_rank
        - semantic: Vector similarity search only
        - hybrid: Both combined via RRF fusion
    """
    node_ids_scores: list[tuple[uuid.UUID, float]] = []

    if mode == "lexical":
        node_ids_scores = await search_repo.lexical_search(
            db, user_id, query, node_type=node_type, tags=tags, limit=limit
        )
    elif mode == "semantic":
        embedding_service = get_embedding_service()
        embeddings = await embedding_service.embed([query])
        query_embedding = embeddings[0]
        node_ids_scores = await search_repo.semantic_search(
            db, user_id, query_embedding, node_type=node_type, tags=tags, limit=limit
        )
    elif mode == "hybrid":
        embedding_service = get_embedding_service()
        embeddings = await embedding_service.embed([query])
        query_embedding = embeddings[0]
        node_ids_scores = await search_repo.hybrid_search(
            db, user_id, query, query_embedding,
            node_type=node_type, tags=tags, limit=limit
        )
    else:
        # Default to lexical if unknown mode
        node_ids_scores = await search_repo.lexical_search(
            db, user_id, query, node_type=node_type, tags=tags, limit=limit
        )

    # Fetch nodes for the results
    results: list[SearchResult] = []
    if node_ids_scores:
        node_ids = [nid for nid, _ in node_ids_scores]
        stmt = select(Node).where(Node.id.in_(node_ids), Node.user_id == user_id)
        result = await db.execute(stmt)
        nodes_map = {n.id: n for n in result.scalars().all()}

        for node_id, score in node_ids_scores:
            node = nodes_map.get(node_id)
            if node:
                results.append(
                    SearchResult(
                        node=NodeResponse.model_validate(node),
                        score=round(score, 4),
                        matched=mode,
                        snippet=_extract_snippet(node.content),
                    )
                )

    return SearchResponse(results=results, mode=mode, total=len(results))


async def suggest_links(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_id: uuid.UUID,
    limit: int = 5,
) -> SuggestionsResponse:
    """Find semantically similar nodes for link suggestions.

    Excludes the node itself and any nodes already linked to it.
    """
    # Get the node's chunks to compute its embedding
    from app.repositories import node_chunk as chunk_repo

    chunks = await chunk_repo.get_chunks_by_node_id(db, node_id)

    if not chunks or not any(c.embedding for c in chunks):
        return SuggestionsResponse(suggestions=[])

    # Average all chunk embeddings to create a representative vector
    valid_embeddings = [list(c.embedding) for c in chunks if c.embedding is not None]
    if not valid_embeddings:
        return SuggestionsResponse(suggestions=[])

    num_embeddings = len(valid_embeddings)
    dim = len(valid_embeddings[0])
    representative_embedding = [
        sum(valid_embeddings[j][i] for j in range(num_embeddings)) / num_embeddings
        for i in range(dim)
    ]

    # Get already-linked node IDs
    linked_stmt = select(Edge.target_id).where(
        Edge.source_id == node_id, Edge.user_id == user_id
    )
    linked_result = await db.execute(linked_stmt)
    linked_ids = {row[0] for row in linked_result.fetchall()}

    # Also get reverse links
    reverse_stmt = select(Edge.source_id).where(
        Edge.target_id == node_id, Edge.user_id == user_id
    )
    reverse_result = await db.execute(reverse_stmt)
    linked_ids.update(row[0] for row in reverse_result.fetchall())

    # Add self to exclusion set
    linked_ids.add(node_id)

    # Search for similar nodes (get more than needed to account for filtering)
    search_limit = limit + len(linked_ids) + 5
    similar = await search_repo.semantic_search(
        db, user_id, representative_embedding, limit=search_limit
    )

    # Filter out self and already-linked
    suggestions: list[SuggestionResult] = []
    node_ids_to_fetch = [nid for nid, _ in similar if nid not in linked_ids][:limit]

    if node_ids_to_fetch:
        stmt = select(Node).where(Node.id.in_(node_ids_to_fetch), Node.user_id == user_id)
        result = await db.execute(stmt)
        nodes_map = {n.id: n for n in result.scalars().all()}

        # Maintain order from similarity search
        score_map = {nid: score for nid, score in similar if nid not in linked_ids}
        for nid in node_ids_to_fetch:
            node = nodes_map.get(nid)
            if node:
                suggestions.append(
                    SuggestionResult(
                        node=NodeResponse.model_validate(node),
                        score=round(score_map.get(nid, 0.0), 4),
                    )
                )

    return SuggestionsResponse(suggestions=suggestions)
