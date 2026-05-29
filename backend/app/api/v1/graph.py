from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services import edge as edge_service

router = APIRouter()


@router.get("/graph")
async def get_graph(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return all nodes and edges for the current user, shaped for force-graph visualization.

    Returns: {nodes: [{id, label, type, tags, degree}], edges: [{id, source, target, relation}]}
    """
    return await edge_service.get_graph(db, current_user.id)
