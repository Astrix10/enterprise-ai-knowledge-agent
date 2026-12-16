"""Tenant-scoped pgvector similarity search for document passages."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk
from app.services.embedding import EmbeddingProvider


@dataclass(frozen=True, slots=True)
class SearchResult:
    """A retrieved passage with server-owned source metadata and similarity score."""

    document_id: UUID
    filename: str
    page_number: int
    chunk_index: int
    content: str
    distance: float


class VectorRetrievalService:
    """Retrieve nearest embedded chunks from a single tenant using cosine distance."""

    def __init__(self, embedder: EmbeddingProvider) -> None:
        """Inject an embedding provider so query and ingestion vectors stay compatible."""
        self.embedder = embedder

    def search(
        self, session: Session, question: str, tenant_id: UUID, top_k: int = 5
    ) -> list[SearchResult]:
        """Return nearest passages while applying a mandatory tenant boundary."""
        if not question.strip():
            raise ValueError("question must not be empty")
        if not 1 <= top_k <= 20:
            raise ValueError("top_k must be between 1 and 20")

        query_vector = self.embedder.embed(question)
        distance = DocumentChunk.embedding.cosine_distance(query_vector).label("distance")
        statement = (
            select(
                Document.id,
                Document.filename,
                DocumentChunk.page_number,
                DocumentChunk.chunk_index,
                DocumentChunk.content,
                distance,
            )
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(
                Document.tenant_id == tenant_id,
                Document.status == "processed",
                DocumentChunk.embedding.is_not(None),
            )
            .order_by(distance)
            .limit(top_k)
        )
        rows = session.execute(statement).all()
        return [
            SearchResult(
                document_id=row.id,
                filename=row.filename,
                page_number=row.page_number,
                chunk_index=row.chunk_index,
                content=row.content,
                distance=float(row.distance),
            )
            for row in rows
        ]
