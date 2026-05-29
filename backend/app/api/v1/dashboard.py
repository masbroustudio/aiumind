from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.edge import Edge
from app.models.node import Node
from app.models.user import User
from app.schemas.settings import DashboardStatsResponse, RecentNode

router = APIRouter()


@router.get("/stats", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = current_user.id

    # Count nodes
    result = await db.execute(
        select(func.count()).select_from(Node).where(Node.user_id == user_id)
    )
    total_nodes = result.scalar() or 0

    # Count edges
    result = await db.execute(
        select(func.count()).select_from(Edge).where(Edge.user_id == user_id)
    )
    total_edges = result.scalar() or 0

    # Calculate avg links
    avg_links = (total_edges * 2) / total_nodes if total_nodes > 0 else 0.0

    # Type distribution
    result = await db.execute(
        select(Node.node_type, func.count())
        .where(Node.user_id == user_id)
        .group_by(Node.node_type)
    )
    type_rows = result.all()
    type_distribution = {row[0]: row[1] for row in type_rows}

    # Most common type
    most_common_type = None
    if type_distribution:
        most_common_type = max(type_distribution, key=type_distribution.get)

    # Recent nodes (last 10)
    result = await db.execute(
        select(Node.id, Node.title, Node.node_type, Node.created_at)
        .where(Node.user_id == user_id)
        .order_by(Node.created_at.desc())
        .limit(10)
    )
    recent_rows = result.all()
    recent_nodes = [
        RecentNode(
            id=row[0],
            title=row[1],
            node_type=row[2],
            created_at=row[3],
        )
        for row in recent_rows
    ]

    return DashboardStatsResponse(
        total_nodes=total_nodes,
        total_edges=total_edges,
        avg_links=round(avg_links, 2),
        most_common_type=most_common_type,
        type_distribution=type_distribution,
        recent_nodes=recent_nodes,
    )
