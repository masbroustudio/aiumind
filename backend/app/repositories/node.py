import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.node import Node
from app.schemas.node import NodeCreate, NodeUpdate


async def create_node(
    db: AsyncSession, user_id: uuid.UUID, data: NodeCreate
) -> Node:
    node = Node(
        user_id=user_id,
        title=data.title,
        content=data.content,
        node_type=data.node_type,
        tags=data.tags,
        meta=data.meta,
    )
    db.add(node)
    await db.flush()
    await db.refresh(node)
    return node


async def get_node_by_id(
    db: AsyncSession, node_id: uuid.UUID, user_id: uuid.UUID
) -> Node | None:
    result = await db.execute(
        select(Node).where(Node.id == node_id, Node.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def list_nodes(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_type: str | None = None,
    search: str | None = None,
    tags: list[str] | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Node]:
    stmt = select(Node).where(Node.user_id == user_id)

    if node_type:
        stmt = stmt.where(Node.node_type == node_type)

    if search:
        stmt = stmt.where(
            Node.search_tsv.op("@@")(func.plainto_tsquery("english", search))
        )

    if tags:
        stmt = stmt.where(Node.tags.overlap(tags))

    stmt = stmt.order_by(Node.updated_at.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def count_nodes(
    db: AsyncSession,
    user_id: uuid.UUID,
    node_type: str | None = None,
    search: str | None = None,
    tags: list[str] | None = None,
) -> int:
    stmt = select(func.count()).select_from(Node).where(Node.user_id == user_id)

    if node_type:
        stmt = stmt.where(Node.node_type == node_type)

    if search:
        stmt = stmt.where(
            Node.search_tsv.op("@@")(func.plainto_tsquery("english", search))
        )

    if tags:
        stmt = stmt.where(Node.tags.overlap(tags))

    result = await db.execute(stmt)
    return result.scalar_one()


async def update_node(
    db: AsyncSession, node: Node, data: NodeUpdate
) -> Node:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(node, key, value)
    await db.flush()
    await db.refresh(node)
    return node


async def delete_node(db: AsyncSession, node: Node) -> None:
    await db.delete(node)
    await db.flush()
