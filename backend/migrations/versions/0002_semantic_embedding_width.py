"""Move development vectors to the 384-dimensional MiniLM embedding width."""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "0002_semantic_vectors"
down_revision = "0001_documents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Discard incompatible 16D development vectors before widening the column."""
    op.alter_column("document_chunks", "embedding", nullable=True)
    op.alter_column(
        "document_chunks",
        "embedding",
        type_=Vector(384),
        existing_type=Vector(16),
        postgresql_using="NULL::vector(384)",
    )


def downgrade() -> None:
    """Return to the old width; semantic vectors are cleared because dimensions differ."""
    op.alter_column(
        "document_chunks",
        "embedding",
        type_=Vector(16),
        existing_type=Vector(384),
        postgresql_using="NULL::vector(16)",
    )
