"""Contracts for grounded knowledge-question requests and responses."""

from uuid import UUID

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Question and bounded retrieval count."""

    question: str = Field(min_length=3, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=10)


class AnswerSource(BaseModel):
    """Server-resolved citation metadata for a source passage."""

    document_id: UUID
    filename: str
    page_number: int
    chunk_index: int


class AskResponse(BaseModel):
    """Grounded answer with traceable supporting source references."""

    answer: str
    sources: list[AnswerSource]
