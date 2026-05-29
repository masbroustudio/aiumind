"""Node chunks table with pgvector

Revision ID: 003_node_chunks
Revises: 002_nodes_edges
Create Date: 2024-01-20 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "003_node_chunks"
down_revision: Union[str, None] = "002_nodes_edges"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Create node_chunks table
    op.execute("""
        CREATE TABLE node_chunks (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            node_id UUID NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            embedding vector(768),
            token_count INTEGER NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)

    # Create indexes
    op.execute("CREATE INDEX ix_node_chunks_node_id ON node_chunks (node_id)")
    op.execute("CREATE INDEX ix_node_chunks_user_id ON node_chunks (user_id)")

    # Create HNSW index for vector similarity search
    op.execute(
        "CREATE INDEX idx_node_chunks_embedding ON node_chunks "
        "USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS node_chunks")
    op.execute("DROP EXTENSION IF EXISTS vector")
