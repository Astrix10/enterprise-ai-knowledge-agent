"""Deterministic text chunking with overlap and stable chunk ordering.

The chunker preserves enough overlap to reduce boundary loss. It is intentionally independent
of any embedding provider so chunking can be tested and tuned without network calls.
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TextChunk:
    """A text segment and its zero-based position in the source document."""

    index: int
    text: str


class TextChunker:
    """Split normalized text into bounded chunks with configurable character overlap."""

    def __init__(self, chunk_size: int = 1200, chunk_overlap: int = 150) -> None:
        """Initialize chunk sizing and validate that progress is always possible."""
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split(self, text: str) -> list[TextChunk]:
        """Return ordered non-empty chunks; empty or whitespace-only input returns no chunks."""
        normalized = " ".join(text.split())
        if not normalized:
            return []

        chunks: list[TextChunk] = []
        start = 0
        while start < len(normalized):
            end = min(start + self.chunk_size, len(normalized))
            if end < len(normalized):
                boundary = normalized.rfind(" ", start, end)
                if boundary > start:
                    end = boundary
            segment = normalized[start:end].strip()
            if segment:
                chunks.append(TextChunk(index=len(chunks), text=segment))
            if end >= len(normalized):
                break
            start = max(end - self.chunk_overlap, start + 1)
        return chunks
