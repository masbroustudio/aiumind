import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.edge import Edge
from app.repositories import edge as edge_repo
from app.repositories import node as node_repo
from app.schemas.edge import EdgeCreate


async def create_edge(
    db: AsyncSession, user_id: uuid.UUID, data: EdgeCreate
) -> Edge:
    # Prevent self-edges
    if data.source_id == data.target_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Self-edges are not allowed",
        )

    # Verify both nodes belong to the user
    source = await node_repo.get_node_by_id(db, data.source_id, user_id)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source node not found",
        )

    target = await node_repo.get_node_by_id(db, data.target_id, user_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target node not found",
        )

    try:
        return await edge_repo.create_edge(db, user_id, data)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Edge already exists (duplicate source, target, and relation)",
        )


async def list_edges(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_id: uuid.UUID | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Edge], int]:
    edges = await edge_repo.list_edges_for_user(db, user_id, node_id, limit, offset)
    total = await edge_repo.count_edges_for_user(db, user_id, node_id)
    return edges, total


async def delete_edge(
    db: AsyncSession, edge_id: uuid.UUID, user_id: uuid.UUID
) -> None:
    edge = await edge_repo.get_edge_by_id(db, edge_id, user_id)
    if not edge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Edge not found",
        )
    await edge_repo.delete_edge(db, edge)


async def get_graph(db: AsyncSession, user_id: uuid.UUID) -> dict:
    return await edge_repo.get_graph_data(db, user_id)
