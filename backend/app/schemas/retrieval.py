"""Validated contracts for similarity-search requests and results."""

from uuid import UUID

from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):
    """Natural-language query and bounded number of passages to retrieve."""

    question: str = Field(min_length=3, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=20)


class RetrievedSource(BaseModel):
    """A retrieved passage and its traceable document location."""

    document_id: UUID
    filename: str
    page_number: int
    chunk_index: int
    content: str
    cosine_distance: float


class RetrievalResponse(BaseModel):
    """Evidence passages; this endpoint does not generate an LLM answer."""

    query: str
    results: list[RetrievedSource]
