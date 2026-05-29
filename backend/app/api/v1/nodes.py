import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.edge import EdgeCreate
from app.schemas.node import NodeCreate, NodeListResponse, NodeResponse, NodeUpdate
from app.schemas.search import SuggestionsResponse
from app.services import edge as edge_service
from app.services import node as node_service
from app.services import search as search_service
from app.services.embedding_task import embed_node

router = APIRouter()


@router.post("", response_model=NodeResponse, status_code=status.HTTP_201_CREATED)
async def create_node(
    body: NodeCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    node = await node_service.create_node(db, current_user.id, body)
    await db.commit()
    background_tasks.add_task(embed_node, node.id, current_user.id)
    return node


@router.get("", response_model=NodeListResponse)
async def list_nodes(
    type: str | None = None,
    search: str | None = None,
    tags: Annotated[list[str] | None, Query()] = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    nodes, total = await node_service.list_nodes(
        db, current_user.id, node_type=type, search=search, tags=tags,
        limit=limit, offset=offset
    )
    return NodeListResponse(
        items=nodes,
        total=total,
        has_more=(offset + limit) < total,
    )


@router.post("/seed-demo", response_model=list[NodeResponse], status_code=status.HTTP_201_CREATED)
async def seed_demo(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Seed demo data (8 nodes + 9 edges). Only works if user has zero nodes."""
    count = await node_service.count_user_nodes(db, current_user.id)
    if count > 0:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already has nodes. Seed only works on empty graph.",
        )

    # Create 8 demo nodes
    demo_nodes_data = [
        NodeCreate(
            title="Neural Networks", node_type="research",
            tags=["deep-learning", "neural-networks", "ai"],
        ),
        NodeCreate(
            title="Attention Is All You Need", node_type="article",
            tags=["nlp", "transformers", "attention"],
        ),
        NodeCreate(
            title="Project Alpha", node_type="note",
            tags=["project", "roadmap", "mlops"],
        ),
        NodeCreate(
            title="AI Strategy Meeting", node_type="meeting",
            tags=["strategy", "rag", "decisions"],
        ),
        NodeCreate(
            title="Python Best Practices", node_type="code",
            tags=["python", "best-practices", "style"],
        ),
        NodeCreate(
            title="Docker Development", node_type="code",
            tags=["docker", "devops", "deployment"],
        ),
        NodeCreate(
            title="Team Directory", node_type="person",
            tags=["team", "contacts", "directory"],
        ),
        NodeCreate(
            title="Graph Design Patterns", node_type="research",
            tags=["knowledge-graph", "patterns", "theory"],
        ),
    ]

    created_nodes = []
    for data in demo_nodes_data:
        node = await node_service.create_node(db, current_user.id, data)
        created_nodes.append(node)

    # Create 9 demo edges (0-indexed references to created_nodes)
    demo_edges = [
        (0, 1, "cites"),
        (0, 4, "references"),
        (2, 0, "uses"),
        (2, 3, "discussed_in"),
        (3, 1, "mentions"),
        (4, 5, "related"),
        (6, 3, "attended"),
        (7, 0, "describes"),
        (7, 2, "applies_to"),
    ]

    for source_idx, target_idx, relation in demo_edges:
        edge_data = EdgeCreate(
            source_id=created_nodes[source_idx].id,
            target_id=created_nodes[target_idx].id,
            relation=relation,
        )
        await edge_service.create_edge(db, current_user.id, edge_data)

    await db.commit()
    return created_nodes


@router.get("/{node_id}", response_model=NodeResponse)
async def get_node(
    node_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await node_service.get_node(db, node_id, current_user.id)


@router.patch("/{node_id}", response_model=NodeResponse)
async def update_node(
    node_id: uuid.UUID,
    body: NodeUpdate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    node = await node_service.update_node(db, node_id, current_user.id, body)
    await db.commit()
    # Re-embed if content or title changed
    if body.content is not None or body.title is not None:
        background_tasks.add_task(embed_node, node.id, current_user.id)
    return node


@router.get("/{node_id}/suggestions", response_model=SuggestionsResponse)
async def get_suggestions(
    node_id: uuid.UUID,
    limit: int = Query(default=5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuggestionsResponse:
    """Get link suggestions for a node based on semantic similarity."""
    # Verify node exists and belongs to user
    await node_service.get_node(db, node_id, current_user.id)
    return await search_service.suggest_links(db, current_user.id, node_id, limit=limit)


@router.delete("/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_node(
    node_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await node_service.delete_node(db, node_id, current_user.id)
    await db.commit()
