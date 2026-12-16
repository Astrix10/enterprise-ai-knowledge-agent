"""Tests for deterministic development embedding adapter invariants."""

import pytest

from app.services.embedding import DeterministicDevelopmentEmbedder


def test_development_embedding_is_repeatable_and_normalized() -> None:
    """Same input produces the same unit-length vector."""
    embedder = DeterministicDevelopmentEmbedder(dimensions=8)
    first = embedder.embed("enterprise knowledge")
    second = embedder.embed("enterprise knowledge")

    assert first == second
    assert len(first) == 8
    assert sum(value * value for value in first) == pytest.approx(1.0)


def test_empty_text_is_rejected() -> None:
    """Blank input must not be embedded."""
    with pytest.raises(ValueError):
        DeterministicDevelopmentEmbedder().embed(" ")
