"""Authenticated document upload and tenant-scoped metadata endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.models.document import Document
from app.models.identity import User
from app.services.audit import record_audit_event
from app.services.storage import get_document_storage
from app.schemas.document import DocumentSummary, DocumentUploadResponse
from app.services.document_extractor import UnsupportedDocumentError
from app.services.ingestion import DocumentIngestionService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED
)
async def upload_document(
    file: Annotated[UploadFile, File()],
    session: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> DocumentUploadResponse:
    """Validate and persist PDF/DOCX content inside the caller's tenant."""
    filename = file.filename or "upload"
    settings = get_settings()
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in {".pdf", ".docx"}:
        raise HTTPException(status_code=415, detail="Only PDF and DOCX files are supported")
    content = await file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail="Uploaded file exceeds the configured size limit",
        )
    if not content:
        raise HTTPException(status_code=422, detail="Uploaded file is empty")
    storage_key: str | None = None
    try:
        document = DocumentIngestionService().ingest(
            session,
            filename,
            file.content_type or "application/octet-stream",
            content,
            tenant_id=user.tenant_id,
            owner_id=user.id,
        )
        storage_key = get_document_storage().put(user.tenant_id, document.id, content)
        document.storage_key = storage_key
        record_audit_event(
            session, tenant_id=user.tenant_id, actor_id=user.id,
            action="document.uploaded", resource_type="document", resource_id=document.id,
            metadata={"filename": filename, "bytes": len(content)},
        )
        session.commit()
        session.refresh(document)
    except UnsupportedDocumentError as error:
        session.rollback()
        raise HTTPException(status_code=415, detail=str(error)) from error
    except ValueError as error:
        session.rollback()
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception:
        session.rollback()
        if storage_key is not None:
            try:
                get_document_storage().delete(storage_key)
            except Exception:
                pass
        raise
    finally:
        await file.close()
    return DocumentUploadResponse(
        id=document.id,
        filename=document.filename,
        status=document.status,
        created_at=document.created_at,
    )


@router.get("", response_model=list[DocumentSummary])
def list_documents(
    session: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[DocumentSummary]:
    """List only documents belonging to the authenticated tenant."""
    rows = session.scalars(
        select(Document)
        .where(Document.tenant_id == user.tenant_id)
        .order_by(Document.created_at.desc())
    ).all()
    return [DocumentSummary.model_validate(row) for row in rows]


@router.get("/{document_id}", response_model=DocumentSummary)
def get_document(
    document_id: UUID,
    session: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> DocumentSummary:
    """Return metadata only when the document belongs to the current tenant."""
    row = session.scalar(
        select(Document).where(
            Document.id == document_id, Document.tenant_id == user.tenant_id
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentSummary.model_validate(row)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: UUID,
    session: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> None:
    """Allow tenant admins or the document owner to delete a document and its chunks."""
    statement = select(Document).where(
        Document.id == document_id, Document.tenant_id == user.tenant_id
    )
    row = session.scalar(statement)
    if row is None or (user.role != "admin" and row.owner_id != user.id):
        raise HTTPException(status_code=404, detail="Document not found")
    storage_key = row.storage_key
    record_audit_event(
        session, tenant_id=user.tenant_id, actor_id=user.id,
        action="document.deleted", resource_type="document", resource_id=row.id,
        metadata={"filename": row.filename},
    )
    session.delete(row)
    session.commit()
    if storage_key:
        get_document_storage().delete(storage_key)
