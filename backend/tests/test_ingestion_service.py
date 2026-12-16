"""Unit tests for ingestion orchestration without a running PostgreSQL service."""

from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.services.ingestion import DocumentIngestionService


class FakeSession:
    """Capture ORM objects and assign an identifier on flush."""

    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def flush(self):
        for item in self.items:
            if getattr(item, "id", None) is None and hasattr(item, "filename"):
                item.id = uuid4()


def test_ingestion_persists_page_aware_tenant_owned_chunks() -> None:
    """The pipeline preserves source pages, owner metadata and 384D vectors."""
    session = FakeSession()
    service = DocumentIngestionService()
    service.extractor = SimpleNamespace(
        extract=lambda *_: [SimpleNamespace(page_number=3, text="Text here")]
    )
    service.chunker = SimpleNamespace(
        split=lambda *_: [SimpleNamespace(index=0, text="Text here")]
    )
    service.embedder = SimpleNamespace(embed=lambda *_: [0.0] * 384)
    tenant_id, owner_id = uuid4(), uuid4()
    document = service.ingest(
        session, "guide.pdf", "application/pdf", b"pdf", tenant_id, owner_id
    )
    assert document.status == "processed" and document.chunk_count == 1
    assert document.tenant_id == tenant_id and document.owner_id == owner_id
    assert session.items[1].page_number == 3
    assert len(session.items[1].embedding) == 384


def test_ingestion_rejects_empty_extraction() -> None:
    """An empty extraction must not create a document record."""
    session = FakeSession()
    service = DocumentIngestionService()
    service.extractor = SimpleNamespace(extract=lambda *_: [])
    with pytest.raises(ValueError, match="No extractable text"):
        service.ingest(session, "empty.pdf", "application/pdf", b"pdf", uuid4(), uuid4())
    assert not session.items
