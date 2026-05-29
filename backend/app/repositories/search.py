import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def lexical_search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    node_type: str | None = None,
    tags: list[str] | None = None,
    limit: int = 10,
) -> list[tuple[uuid.UUID, float]]:
    """Full-text search on nodes using ts_rank. Returns (node_id, score) tuples."""
    conditions = "user_id = :user_id AND search_tsv @@ plainto_tsquery('english', :query)"
    params: dict = {"user_id": user_id, "query": query, "limit": limit}

    if node_type:
        conditions += " AND node_type = :node_type"
        params["node_type"] = node_type

    if tags:
        conditions += " AND tags && :tags"
        params["tags"] = tags

    sql = f"""
        SELECT id, ts_rank(search_tsv, plainto_tsquery('english', :query)) AS score
        FROM nodes
        WHERE {conditions}
        ORDER BY score DESC
        LIMIT :limit
    """
    result = await db.execute(text(sql), params)
    return [(row[0], float(row[1])) for row in result.fetchall()]


async def semantic_search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query_embedding: list[float],
    node_type: str | None = None,
    tags: list[str] | None = None,
    limit: int = 10,
) -> list[tuple[uuid.UUID, float]]:
    """Vector similarity search on node_chunks. Returns (node_id, score) tuples.

    Groups by node_id, returning the best (lowest distance) score per node.
    Optionally filters by node_type and tags via a join to the nodes table.
    """
    embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"

    conditions = "nc.user_id = :user_id AND nc.embedding IS NOT NULL"
    params: dict = {"user_id": user_id, "embedding": embedding_str, "limit": limit}

    join_clause = ""
    if node_type or tags:
        join_clause = "JOIN nodes n ON nc.node_id = n.id"
        if node_type:
            conditions += " AND n.node_type = :node_type"
            params["node_type"] = node_type
        if tags:
            conditions += " AND n.tags && :tags"
            params["tags"] = tags

    sql = f"""
        SELECT nc.node_id, MIN(nc.embedding <=> :embedding::vector) AS distance
        FROM node_chunks nc
        {join_clause}
        WHERE {conditions}
        GROUP BY nc.node_id
        ORDER BY distance ASC
        LIMIT :limit
    """
    result = await db.execute(text(sql), params)
    # Convert distance to similarity score (1 - distance)
    return [(row[0], 1.0 - float(row[1])) for row in result.fetchall()]


async def hybrid_search(
    db: AsyncSession,
    user_id: uuid.UUID,
    query: str,
    query_embedding: list[float],
    node_type: str | None = None,
    tags: list[str] | None = None,
    limit: int = 10,
) -> list[tuple[uuid.UUID, float]]:
    """Run both lexical and semantic search, fuse results with RRF (k=60).

    Returns (node_id, fused_score) tuples sorted by fused_score descending.
    """
    k = 60  # RRF constant

    # Run both searches with a larger limit to get good fusion coverage
    search_limit = limit * 3

    lexical_results = await lexical_search(
        db, user_id, query, node_type=node_type, tags=tags, limit=search_limit
    )
    semantic_results = await semantic_search(
        db, user_id, query_embedding, node_type=node_type, tags=tags, limit=search_limit
    )

    # Compute RRF scores
    rrf_scores: dict[uuid.UUID, float] = {}

    for rank, (node_id, _score) in enumerate(lexical_results):
        rrf_scores[node_id] = rrf_scores.get(node_id, 0.0) + 1.0 / (k + rank + 1)

    for rank, (node_id, _score) in enumerate(semantic_results):
        rrf_scores[node_id] = rrf_scores.get(node_id, 0.0) + 1.0 / (k + rank + 1)

    # Sort by fused score descending and limit
    sorted_results = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
    return sorted_results[:limit]
