"""Tenant-scoped RAG orchestration and citation validation."""

import re
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from app.services.embedding import EmbeddingProvider
from app.services.llm import LLMProvider
from app.services.rag import RagPromptBuilder, RetrievedPassage
from app.services.retrieval import VectorRetrievalService

_CITATION_PATTERN = re.compile(r"\[Source\s+(\d+)\]", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class CitedSource:
    """Traceable source metadata returned alongside an answer."""

    document_id: UUID
    filename: str
    page_number: int
    chunk_index: int


@dataclass(frozen=True, slots=True)
class GroundedAnswer:
    """Generated answer plus the exact evidence passages supplied to the model."""

    answer: str
    sources: list[CitedSource]


class GroundedAnswerService:
    """Retrieve only tenant-authorized evidence before invoking the language model."""

    def __init__(self, embedder: EmbeddingProvider, llm: LLMProvider) -> None:
        """Inject model providers to keep orchestration deterministic in unit tests."""
        self.retrieval = VectorRetrievalService(embedder)
        self.llm = llm
        self.prompt_builder = RagPromptBuilder()

    def answer(
        self, session: Session, tenant_id: UUID, question: str, top_k: int = 5
    ) -> GroundedAnswer:
        """Generate a grounded answer and reject unsupported citation references."""
        matches = self.retrieval.search(
            session, question, tenant_id=tenant_id, top_k=top_k
        )
        if not matches:
            return GroundedAnswer(
                answer=(
                    "I could not find relevant evidence in the documents "
                    "available to your workspace."
                ),
                sources=[],
            )
        passages = [
            RetrievedPassage(
                text=item.content,
                document_id=str(item.document_id),
                filename=item.filename,
                page_number=item.page_number,
                chunk_index=item.chunk_index,
            )
            for item in matches
        ]
        answer = self.llm.generate(self.prompt_builder.build(question, passages))
        referenced = {int(value) for value in _CITATION_PATTERN.findall(answer)}
        valid_indices = set(range(1, len(matches) + 1))
        if referenced - valid_indices:
            raise ValueError("The language model returned a citation outside the evidence set")
        if not referenced:
            normalized_answer = answer.casefold()
            abstention_markers = (
                "insufficient evidence",
                "not enough information",
                "cannot answer",
                "could not find",
            )
            if any(marker in normalized_answer for marker in abstention_markers):
                return GroundedAnswer(answer=answer, sources=[])
            raise ValueError("The language model did not cite any retrieved evidence")
        sources = [
            CitedSource(
                document_id=item.document_id,
                filename=item.filename,
                page_number=item.page_number,
                chunk_index=item.chunk_index,
            )
            for index, item in enumerate(matches, start=1)
            if index in referenced
        ]
        return GroundedAnswer(answer=answer, sources=sources)
