"""Tests for grounded prompt construction and evidence requirements."""

import pytest

from app.services.rag import RagPromptBuilder, RetrievedPassage


def test_prompt_marks_document_text_as_untrusted_and_includes_provenance() -> None:
    """Retrieved text is bracketed as evidence and keeps source page metadata."""
    passage = RetrievedPassage("MFA is required.", "doc-1", "policy.pdf", 3, 0)
    prompt = RagPromptBuilder().build("Is MFA required?", [passage])

    assert "untrusted data" in prompt
    assert "policy.pdf, page 3" in prompt
    assert "MFA is required." in prompt


def test_prompt_requires_evidence() -> None:
    """A prompt must not be generated without at least one retrieved passage."""
    with pytest.raises(ValueError):
        RagPromptBuilder().build("Question?", [])
