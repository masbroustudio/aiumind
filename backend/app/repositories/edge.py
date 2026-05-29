import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.edge import Edge
from app.models.node import Node
from app.schemas.edge import EdgeCreate


async def create_edge(
    db: AsyncSession, user_id: uuid.UUID, data: EdgeCreate
) -> Edge:
    edge = Edge(
        user_id=user_id,
        source_id=data.source_id,
        target_id=data.target_id,
        relation=data.relation,
        meta=data.meta,
    )
    db.add(edge)
    await db.flush()
    await db.refresh(edge)
    return edge


async def get_edge_by_id(
    db: AsyncSession, edge_id: uuid.UUID, user_id: uuid.UUID
) -> Edge | None:
    result = await db.execute(
        select(Edge).where(Edge.id == edge_id, Edge.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def list_edges_for_user(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_id: uuid.UUID | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Edge]:
    stmt = select(Edge).where(Edge.user_id == user_id)

    if node_id:
        stmt = stmt.where(
            or_(Edge.source_id == node_id, Edge.target_id == node_id)
        )

    stmt = stmt.order_by(Edge.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def count_edges_for_user(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_id: uuid.UUID | None = None,
) -> int:
    stmt = select(func.count()).select_from(Edge).where(Edge.user_id == user_id)

    if node_id:
        stmt = stmt.where(
            or_(Edge.source_id == node_id, Edge.target_id == node_id)
        )

    result = await db.execute(stmt)
    return result.scalar_one()


async def delete_edge(db: AsyncSession, edge: Edge) -> None:
    await db.delete(edge)
    await db.flush()


async def get_graph_data(
    db: AsyncSession, user_id: uuid.UUID
) -> dict:
    """Return all nodes and edges for a user, shaped for force-graph visualization."""
    nodes_result = await db.execute(
        select(Node).where(Node.user_id == user_id).order_by(Node.created_at)
    )
    nodes = list(nodes_result.scalars().all())

    edges_result = await db.execute(
        select(Edge).where(Edge.user_id == user_id).order_by(Edge.created_at)
    )
    edges = list(edges_result.scalars().all())

    # Calculate degree for each node
    degree_map: dict[uuid.UUID, int] = {}
    for node in nodes:
        degree_map[node.id] = 0
    for edge in edges:
        degree_map[edge.source_id] = degree_map.get(edge.source_id, 0) + 1
        degree_map[edge.target_id] = degree_map.get(edge.target_id, 0) + 1

    graph_nodes = [
        {
            "id": str(node.id),
            "label": node.title,
            "type": node.node_type,
            "tags": node.tags or [],
            "degree": degree_map.get(node.id, 0),
        }
        for node in nodes
    ]

    graph_edges = [
        {
            "id": str(edge.id),
            "source": str(edge.source_id),
            "target": str(edge.target_id),
            "relation": edge.relation,
        }
        for edge in edges
    ]

    return {"nodes": graph_nodes, "edges": graph_edges}
