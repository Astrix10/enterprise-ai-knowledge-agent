"""Authenticated tenant-scoped semantic passage retrieval endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.identity import User
from app.schemas.retrieval import RetrievalRequest, RetrievalResponse, RetrievedSource
from app.services.embedding import get_embedding_provider
from app.services.retrieval import VectorRetrievalService

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


@router.post("/search", response_model=RetrievalResponse)
def search_passages(
    request: RetrievalRequest,
    session: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> RetrievalResponse:
    """Return evidence passages from the authenticated tenant only."""
    service = VectorRetrievalService(get_embedding_provider())
    matches = service.search(
        session, request.question, tenant_id=user.tenant_id, top_k=request.top_k
    )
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
