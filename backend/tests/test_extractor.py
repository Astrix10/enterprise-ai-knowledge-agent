"""Tests for supported-format validation in document extraction."""

import pytest

from app.services.document_extractor import DocumentExtractor, UnsupportedDocumentError


def test_unsupported_extension_is_rejected() -> None:
    """Unknown formats should fail explicitly rather than be treated as text."""
    with pytest.raises(UnsupportedDocumentError):
        DocumentExtractor().extract("payload.exe", b"not a document")


def test_empty_document_is_rejected() -> None:
    """Empty uploads should not enter the ingestion pipeline."""
    with pytest.raises(ValueError, match="must not be empty"):
        DocumentExtractor().extract("policy.pdf", b"")
