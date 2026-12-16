"""Request and response contracts for knowledge questions."""

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Natural-language question submitted by an authenticated user."""

    question: str = Field(min_length=3, max_length=4000)


class SourceReference(BaseModel):
    """Traceable source metadata attached to an answer."""

    document_id: str
    filename: str
    page_number: int
    chunk_index: int


class AskResponse(BaseModel):
    """Grounded answer plus source references; never implies unsupported evidence."""

    answer: str
    sources: list[SourceReference] = Field(default_factory=list)
    grounded: bool = True
