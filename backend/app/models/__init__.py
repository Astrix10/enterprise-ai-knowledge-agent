"""Import mapped models so they are registered with Base.metadata."""
from app.models.document import Document, DocumentChunk

__all__ = ["Document", "DocumentChunk"]
