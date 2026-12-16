"""Unit tests for RAG citation validation without a live LLM."""

from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.services.answering import GroundedAnswerService


class FakeEmbedder:
    """Supply a fixed-width embedding for service wiring."""

    def embed(self, text: str) -> list[float]:
        return [0.0] * 384


class FakeLLM:
    """Return a preconfigured model response."""

    def __init__(self, response: str) -> None:
        self.response = response

    def generate(self, prompt: str) -> str:
        assert "untrusted_document_content" in prompt
        return self.response


def build_service(response: str) -> GroundedAnswerService:
    """Build a service with one deterministic source passage."""
    service = GroundedAnswerService(FakeEmbedder(), FakeLLM(response))
    document_id = uuid4()
    service.retrieval.search = lambda *args, **kwargs: [
        SimpleNamespace(
            document_id=document_id,
            filename="policy.pdf",
            page_number=4,
            chunk_index=2,
            content="Employees receive annual leave.",
            distance=0.1,
        )
    ]
    return service


def test_answer_returns_only_cited_sources() -> None:
    """The answer response maps valid source indices to trusted server metadata."""
    service = build_service("Employees receive annual leave. [Source 1]")
    result = service.answer(SimpleNamespace(), uuid4(), "What leave is available?")
    assert result.answer.endswith("[Source 1]")
    assert len(result.sources) == 1
    assert result.sources[0].filename == "policy.pdf"


def test_answer_rejects_unknown_source_citation() -> None:
    """The model cannot cite source indices absent from the retrieved evidence."""
    service = build_service("The policy says this. [Source 9]")
    with pytest.raises(ValueError, match="outside the evidence"):
        service.answer(SimpleNamespace(), uuid4(), "What leave is available?")


def test_answer_rejects_uncited_claims() -> None:
    """A generated factual answer must reference at least one retrieved source."""
    service = build_service("Employees receive annual leave.")
    with pytest.raises(ValueError, match="did not cite"):
        service.answer(SimpleNamespace(), uuid4(), "What leave is available?")
