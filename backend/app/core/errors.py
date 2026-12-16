"""Shared application exception types and safe error semantics."""


class KnowledgeAgentError(Exception):
    """Base class for expected domain-level application failures."""


class DocumentNotFoundError(KnowledgeAgentError):
    """Raised when a requested document does not exist or is not visible."""


class DocumentAccessDeniedError(KnowledgeAgentError):
    """Raised when a principal is not authorized to access a document."""


class RetrievalUnavailableError(KnowledgeAgentError):
    """Raised when the retrieval dependency cannot serve a query."""
