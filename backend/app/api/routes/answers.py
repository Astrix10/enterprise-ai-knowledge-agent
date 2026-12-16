"""Authenticated endpoint for tenant-scoped, source-cited RAG answers."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.identity import User
from app.schemas.answer import AnswerSource, AskRequest, AskResponse
from app.services.answering import GroundedAnswerService
from app.services.embedding import get_embedding_provider
from app.services.llm import LLMProviderError, get_llm_provider

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/ask", response_model=AskResponse)
def ask_knowledge(
    request: AskRequest,
    session: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> AskResponse:
    """Answer from the authenticated tenant's indexed documents only."""
    try:
        llm_provider = get_llm_provider()
        embedding_provider = get_embedding_provider()
        service = GroundedAnswerService(embedding_provider, llm_provider)
        result = service.answer(session, user.tenant_id, request.question, request.top_k)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except (ValueError, LLMProviderError) as error:
        raise HTTPException(
            status_code=502,
            detail="Answer provider returned an invalid response",
        ) from error
    return AskResponse(
        answer=result.answer,
        sources=[
            AnswerSource(
                document_id=source.document_id,
                filename=source.filename,
                page_number=source.page_number,
                chunk_index=source.chunk_index,
            )
            for source in result.sources
        ],
    )
