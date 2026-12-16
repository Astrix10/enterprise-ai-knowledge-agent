"""Persistence model metadata tests that do not require a live database."""

from app.db.base import Base
from app.models import Document, DocumentChunk


def test_document_tables_and_foreign_key_are_registered() -> None:
    """Both tables and the document-to-chunk foreign key must be mapped."""
    assert {"documents", "document_chunks"} <= set(Base.metadata.tables)
    foreign_keys = DocumentChunk.__table__.c.document_id.foreign_keys
    assert any(key.target_fullname == "documents.id" for key in foreign_keys)
    assert Document.__tablename__ == "documents"
