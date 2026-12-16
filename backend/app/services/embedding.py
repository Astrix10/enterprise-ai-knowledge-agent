"""Embedding provider protocol and deterministic development adapter.

The deterministic adapter is for tests and local wiring only. It is not a semantic embedding model
and must never be used to claim meaningful retrieval quality.
"""

from hashlib import sha256
from typing import Protocol


class EmbeddingProvider(Protocol):
    """Contract implemented by production embedding model adapters."""

    def embed(self, text: str) -> list[float]:
        """Convert text into a fixed-dimension numeric vector."""
        ...


class DeterministicDevelopmentEmbedder:
    """Produce reproducible normalized vectors for deterministic tests and local examples."""

    def __init__(self, dimensions: int = 16) -> None:
        """Configure the vector width used by this development-only implementation."""
        if dimensions < 2:
            raise ValueError("dimensions must be at least 2")
        self.dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        """Map text bytes deterministically to a normalized vector; not semantic."""
        if not text.strip():
            raise ValueError("text must not be empty")
        raw = sha256(text.encode("utf-8")).digest()
        values = [((raw[index % len(raw)] / 127.5) - 1.0) for index in range(self.dimensions)]
        norm = sum(value * value for value in values) ** 0.5
        return [value / norm for value in values]
