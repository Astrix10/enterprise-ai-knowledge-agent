"""HTTP endpoint for semantic passage retrieval."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.retrieval import RetrievalRequest, RetrievalResponse, RetrievedSource
from app.services.embedding import get_embedding_provider
from app.services.retrieval import VectorRetrievalService

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


@router.post("/search", response_model=RetrievalResponse)
def search_passages(
    request: RetrievalRequest,
    session: Annotated[Session, Depends(get_db)],
) -> RetrievalResponse:
    """Return source passages ranked by semantic similarity to the question."""
    service = VectorRetrievalService(get_embedding_provider())
    matches = service.search(session, request.question, request.top_k)
    return RetrievalResponse(
        query=request.question,
        results=[
            RetrievedSource(
                document_id=match.document_id,
                filename=match.filename,
                page_number=match.page_number,
                chunk_index=match.chunk_index,
                content=match.content,
                cosine_distance=match.distance,
            )
            for match in matches
        ],
    )
