"""Unit tests for vector retrieval query construction and validation."""

from types import SimpleNamespace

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
        service.search(SimpleNamespace(), "What is the policy?", top_k=21)


def test_retrieval_rejects_blank_question() -> None:
    """Blank questions must not reach the embedding model."""
    service = VectorRetrievalService(FakeEmbedder())
    with pytest.raises(ValueError, match="question"):
        service.search(SimpleNamespace(), "   ")
