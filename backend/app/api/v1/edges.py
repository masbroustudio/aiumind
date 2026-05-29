import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.edge import EdgeCreate, EdgeListResponse, EdgeResponse
from app.services import edge as edge_service

router = APIRouter()


@router.post("", response_model=EdgeResponse, status_code=status.HTTP_201_CREATED)
async def create_edge(
    body: EdgeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    edge = await edge_service.create_edge(db, current_user.id, body)
    await db.commit()
    return edge


@router.get("", response_model=EdgeListResponse)
async def list_edges(
    node_id: uuid.UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    edges, total = await edge_service.list_edges(
        db, current_user.id, node_id=node_id, limit=limit, offset=offset
    )
    return EdgeListResponse(
        items=edges,
        total=total,
        has_more=(offset + limit) < total,
    )


@router.delete("/{edge_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_edge(
    edge_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await edge_service.delete_edge(db, edge_id, current_user.id)
    await db.commit()
