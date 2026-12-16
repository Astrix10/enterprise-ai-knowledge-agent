"""Unit tests for vector retrieval validation and tenant query scoping."""

from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.services.retrieval import VectorRetrievalService


class FakeEmbedder:
    """Return a fixed vector for deterministic service tests."""

    def embed(self, text: str) -> list[float]:
        return [0.0] * 384


def test_retrieval_rejects_invalid_top_k() -> None:
    """The retrieval service must enforce its public result limit."""
    service = VectorRetrievalService(FakeEmbedder())
    with pytest.raises(ValueError, match="top_k"):
        service.search(SimpleNamespace(), "What is the policy?", uuid4(), top_k=21)


def test_retrieval_rejects_blank_question() -> None:
    """Blank questions must not reach the embedding model."""
    service = VectorRetrievalService(FakeEmbedder())
    with pytest.raises(ValueError, match="question"):
        service.search(SimpleNamespace(), "   ", uuid4())


def test_retrieval_requires_tenant_scope_in_query() -> None:
    """Every vector query must include the authenticated tenant identifier."""
    class CaptureSession:
        statement = None

        def execute(self, statement):
            self.statement = statement
            return SimpleNamespace(all=lambda: [])

    session = CaptureSession()
    tenant_id = uuid4()
    service = VectorRetrievalService(FakeEmbedder())
    assert service.search(session, "leave policy", tenant_id) == []
    compiled = str(session.statement.compile(compile_kwargs={"literal_binds": True}))
    assert str(tenant_id) in compiled
    assert "documents.tenant_id" in compiled
