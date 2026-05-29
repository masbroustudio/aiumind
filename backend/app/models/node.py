import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class Node(Base):
    __tablename__ = "nodes"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(sa.String, nullable=False)
    content: Mapped[str | None] = mapped_column(sa.Text, nullable=True)
    node_type: Mapped[str] = mapped_column(sa.String, nullable=False, server_default="note")
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(sa.String), nullable=True)
    meta: Mapped[dict | None] = mapped_column(sa.JSON, nullable=True)
    search_tsv: Mapped[str | None] = mapped_column(TSVECTOR, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()
    )

    __table_args__ = (
        sa.Index("ix_nodes_search_tsv", "search_tsv", postgresql_using="gin"),
        sa.Index("ix_nodes_user_id_node_type", "user_id", "node_type"),
        sa.Index("ix_nodes_user_id_updated_at", "user_id", sa.text("updated_at DESC")),
    )
