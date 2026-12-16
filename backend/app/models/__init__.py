"""Import mapped models so they are registered with Base.metadata."""

from app.models.document import Document, DocumentChunk
from app.models.identity import Tenant, User

__all__ = ["Document", "DocumentChunk", "Tenant", "User"]
