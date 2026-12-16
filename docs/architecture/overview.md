# Architecture overview

## Current implementation

The initial foundation contains a FastAPI application, a process-level health route, a versioned API health route, typed environment settings, and a local PostgreSQL/pgvector Compose service.

## Target architecture

The planned ingestion flow is upload validation -> text extraction -> chunking -> embedding generation -> persistence with source metadata. The planned query flow is user authorization -> query embedding -> permission-filtered retrieval -> optional reranking -> answer generation -> source references.

The two flows are intentionally separated. Ingestion is an asynchronous workload in the target design; question answering is a latency-sensitive request workflow.

## Security boundary

Document permissions must be applied before retrieved text is passed to an LLM. Uploaded files and retrieved text are untrusted input. Provider credentials must be supplied through environment/secret management and must never be committed.

## Non-goals for the foundation release

The initial commit series does not claim production SSO, multi-tenant isolation, OCR, asynchronous workers, provider-specific model integration, or production observability. These require separate implementation and validation.
