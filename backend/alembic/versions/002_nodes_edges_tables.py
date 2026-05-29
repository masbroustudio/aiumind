"""Nodes and edges tables

Revision ID: 002_nodes_edges
Revises: 001_initial
Create Date: 2024-01-15 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY, TSVECTOR

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "002_nodes_edges"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create nodes table
    op.create_table(
        "nodes",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("node_type", sa.String(), server_default="note", nullable=False),
        sa.Column("tags", ARRAY(sa.String()), nullable=True),
        sa.Column("meta", sa.JSON(), nullable=True),
        sa.Column("search_tsv", TSVECTOR(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_nodes_user_id", "nodes", ["user_id"])
    op.create_index("ix_nodes_search_tsv", "nodes", ["search_tsv"], postgresql_using="gin")
    op.create_index("ix_nodes_user_id_node_type", "nodes", ["user_id", "node_type"])
    op.create_index(
        "ix_nodes_user_id_updated_at", "nodes", ["user_id", sa.text("updated_at DESC")]
    )

    # Create edges table
    op.create_table(
        "edges",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("target_id", sa.Uuid(), nullable=False),
        sa.Column("relation", sa.String(), server_default="related", nullable=False),
        sa.Column("meta", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["nodes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["target_id"], ["nodes.id"], ondelete="CASCADE"),
        sa.UniqueConstraint(
            "user_id", "source_id", "target_id", "relation",
            name="uq_edges_user_source_target_relation",
        ),
    )
    op.create_index("ix_edges_user_id", "edges", ["user_id"])
    op.create_index("ix_edges_source_id", "edges", ["source_id"])
    op.create_index("ix_edges_target_id", "edges", ["target_id"])

    # Create trigger function to auto-update search_tsv
    op.execute("""
        CREATE OR REPLACE FUNCTION nodes_search_tsv_trigger() RETURNS trigger AS $$
        BEGIN
            NEW.search_tsv :=
                setweight(to_tsvector('english', COALESCE(NEW.title, '')), 'A') ||
                setweight(to_tsvector('english', COALESCE(NEW.content, '')), 'B');
            RETURN NEW;
        END
        $$ LANGUAGE plpgsql;
    """)

    # Attach trigger to nodes table
    op.execute("""
        CREATE TRIGGER tsvector_update_nodes
        BEFORE INSERT OR UPDATE ON nodes
        FOR EACH ROW EXECUTE FUNCTION nodes_search_tsv_trigger();
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS tsvector_update_nodes ON nodes")
    op.execute("DROP FUNCTION IF EXISTS nodes_search_tsv_trigger()")
    op.drop_table("edges")
    op.drop_table("nodes")
