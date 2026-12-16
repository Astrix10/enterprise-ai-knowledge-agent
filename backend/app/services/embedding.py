"""Embedding provider contract and configurable semantic/development adapters."""

from functools import lru_cache
from hashlib import sha256
from math import sqrt
from typing import Protocol

from app.core.config import get_settings


class EmbeddingProvider(Protocol):
    """Contract implemented by fixed-dimension text embedding adapters."""

    dimensions: int

    def embed(self, text: str) -> list[float]:
        """Convert non-empty text into a normalized vector."""
        ...


class DeterministicDevelopmentEmbedder:
    """Produce reproducible vectors for tests; these vectors are not semantic."""

    def __init__(self, dimensions: int = 384) -> None:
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
        norm = sqrt(sum(value * value for value in values))
        return [value / norm for value in values]


class SentenceTransformerEmbedder:
    """Generate semantic vectors with the local all-MiniLM-L6-v2 model."""

    dimensions = 384

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        """Load the configured model when the provider is first instantiated."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as error:
            raise RuntimeError(
                "Install the optional ML dependencies with: pip install -e '.[ml]'"
            ) from error
        self._model = SentenceTransformer(model_name)

    def embed(self, text: str) -> list[float]:
        """Encode text into a normalized 384-dimensional semantic embedding."""
        if not text.strip():
            raise ValueError("text must not be empty")
        vector = self._model.encode(text, normalize_embeddings=True)
        result = [float(value) for value in vector.tolist()]
        if len(result) != self.dimensions:
            raise ValueError(f"Expected {self.dimensions} dimensions, received {len(result)}")
        return result


@lru_cache(maxsize=1)
def get_embedding_provider() -> EmbeddingProvider:
    """Build the configured provider once per application process."""
    settings = get_settings()
    if settings.embedding_provider == "sentence-transformers":
        return SentenceTransformerEmbedder(settings.embedding_model)
    return DeterministicDevelopmentEmbedder(dimensions=settings.embedding_dimensions)
