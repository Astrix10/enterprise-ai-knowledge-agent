"""Persistence model metadata tests that do not require a live database."""

from app.db.base import Base
from app.models import Document, DocumentChunk, Tenant, User


def test_document_tables_and_foreign_keys_are_registered() -> None:
    """Identity, document and chunk tables must have their tenant relationships."""
    assert {"tenants", "users", "documents", "document_chunks"} <= set(Base.metadata.tables)
    chunk_foreign_keys = DocumentChunk.__table__.c.document_id.foreign_keys
    assert any(key.target_fullname == "documents.id" for key in chunk_foreign_keys)
    document_tenant_fks = Document.__table__.c.tenant_id.foreign_keys
    assert any(key.target_fullname == "tenants.id" for key in document_tenant_fks)
    owner_foreign_keys = Document.__table__.c.owner_id.foreign_keys
    assert any(key.target_fullname == "users.id" for key in owner_foreign_keys)
    user_tenant_fks = User.__table__.c.tenant_id.foreign_keys
    assert any(key.target_fullname == "tenants.id" for key in user_tenant_fks)
    assert Tenant.__tablename__ == "tenants"
    assert Document.__tablename__ == "documents"
