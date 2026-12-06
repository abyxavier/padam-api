"""add_hnsw_index_on_movies_embedding

Revision ID: 3bd4fc1a094c
Revises: 98348ee94cff
Create Date: 2026-08-02 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3bd4fc1a094c'
down_revision: Union[str, Sequence[str], None] = '98348ee94cff'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


INDEX_NAME = "idx_movies_embedding_hnsw"


def upgrade() -> None:
    """Upgrade schema."""
    # m: max links per node per layer (higher = more accurate, bigger index)
    # ef_construction: candidate pool size while building the graph
    #                  (higher = better quality index, slower to build)
    op.execute(
        f"""
        CREATE INDEX {INDEX_NAME}
        ON _movies_
        USING hnsw (embedding vector_cosine_ops)
        WITH (m = 16, ef_construction = 64)
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(f"DROP INDEX IF EXISTS {INDEX_NAME}")