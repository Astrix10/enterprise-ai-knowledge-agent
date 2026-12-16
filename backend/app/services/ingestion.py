"""Coordinate extraction, chunking, embedding and tenant-owned persistence."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk
from app.services.chunking import TextChunker
from app.services.document_extractor import DocumentExtractor
from app.services.embedding import EmbeddingProvider, get_embedding_provider


class DocumentIngestionService:
    """Persist metadata and page-aware chunks in the caller's transaction."""

    def __init__(
        self,
        extractor=None,
        chunker=None,
        embedder: EmbeddingProvider | None = None,
    ) -> None:
        """Allow pipeline components to be replaced in isolated unit tests."""
        self.extractor = extractor or DocumentExtractor()
        self.chunker = chunker or TextChunker()
        self.embedder = embedder or get_embedding_provider()

    def ingest(
        self,
        session: Session,
        filename: str,
        content_type: str,
        content: bytes,
        tenant_id: UUID,
        owner_id: UUID,
    ) -> Document:
        """Extract, chunk and persist within the authenticated tenant's ownership boundary."""
        pages = self.extractor.extract(filename, content)
        if not pages:
            raise ValueError("No extractable text was found in the uploaded document")
        document = Document(
            tenant_id=tenant_id,
            owner_id=owner_id,
            filename=filename,
            content_type=content_type,
            status="processing",
        )
        session.add(document)
        session.flush()
        index = 0
        for page in pages:
            for chunk in self.chunker.split(page.text):
                session.add(
                    DocumentChunk(
                        document_id=document.id,
                        chunk_index=index,
                        page_number=page.page_number,
                        content=chunk.text,
                        embedding=self.embedder.embed(chunk.text),
                    )
                )
                index += 1
        if index == 0:
            raise ValueError("No extractable text was found in the uploaded document")
        document.chunk_count = index
        document.status = "processed"
        session.flush()
        return document
