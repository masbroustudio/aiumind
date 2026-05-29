import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.node import Node
from app.repositories import node as node_repo
from app.schemas.node import NodeCreate, NodeUpdate

ALLOWED_NODE_TYPES = {"note", "idea", "research", "meeting", "code", "article", "book", "person"}


async def create_node(
    db: AsyncSession, user_id: uuid.UUID, data: NodeCreate
) -> Node:
    if data.node_type not in ALLOWED_NODE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid node_type: {data.node_type}",
        )
    return await node_repo.create_node(db, user_id, data)


async def get_node(
    db: AsyncSession, node_id: uuid.UUID, user_id: uuid.UUID
) -> Node:
    node = await node_repo.get_node_by_id(db, node_id, user_id)
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found",
        )
    return node


async def list_nodes(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_type: str | None = None,
    search: str | None = None,
    tags: list[str] | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Node], int]:
    nodes = await node_repo.list_nodes(db, user_id, node_type, search, tags, limit, offset)
    total = await node_repo.count_nodes(db, user_id, node_type, search, tags)
    return nodes, total


async def update_node(
    db: AsyncSession, node_id: uuid.UUID, user_id: uuid.UUID, data: NodeUpdate
) -> Node:
    node = await get_node(db, node_id, user_id)
    return await node_repo.update_node(db, node, data)


async def delete_node(
    db: AsyncSession, node_id: uuid.UUID, user_id: uuid.UUID
) -> None:
    node = await get_node(db, node_id, user_id)
    await node_repo.delete_node(db, node)


async def count_user_nodes(db: AsyncSession, user_id: uuid.UUID) -> int:
    return await node_repo.count_nodes(db, user_id)
