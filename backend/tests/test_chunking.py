"""Unit tests for chunk boundaries, overlap, and empty input handling."""

import pytest

from app.services.chunking import TextChunker


def test_empty_text_returns_no_chunks() -> None:
    """Whitespace-only input should not create empty vector records."""
    assert TextChunker().split("  \n ") == []


def test_chunks_are_ordered_and_bounded() -> None:
    """Every produced segment respects configured maximum size."""
    chunks = TextChunker(chunk_size=20, chunk_overlap=5).split("one two three four five six seven")
    assert len(chunks) > 1
    assert [chunk.index for chunk in chunks] == list(range(len(chunks)))
    assert all(0 < len(chunk.text) <= 20 for chunk in chunks)


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(0, 0), (10, -1), (10, 10)],
)
def test_invalid_chunk_configuration_is_rejected(size: int, overlap: int) -> None:
    """Invalid sizing must fail early instead of creating a non-progressing loop."""
    with pytest.raises(ValueError):
        TextChunker(chunk_size=size, chunk_overlap=overlap)
