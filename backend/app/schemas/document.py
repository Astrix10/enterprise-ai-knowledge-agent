"""Validated document API schemas with explicit public response fields."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DocumentUploadResponse(BaseModel):
    """Response metadata for a document accepted for processing."""

    id: UUID
    filename: str
    status: str = Field(description="Processing state, initially accepted or queued.")
    created_at: datetime


class DocumentSummary(BaseModel):
    """Safe document summary returned to authorized clients."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    filename: str
    status: str
    created_at: datetime
