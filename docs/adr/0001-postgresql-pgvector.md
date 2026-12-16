# ADR 0001: Use PostgreSQL with pgvector for the initial vector store

- **Status:** Accepted for the prototype
- **Date:** 2026-12-17

## Context

The first version needs relational metadata (users, documents, permissions and chunks) alongside vector similarity search. A separate vector database would add operational components before scale requirements are known.

## Decision

Use PostgreSQL with the pgvector extension for the prototype. Store document ownership and permission metadata relationally and perform authorization-aware retrieval in the database layer.

## Consequences

- One database simplifies local setup and transactional metadata management.
- pgvector supports vector indexing and similarity operators.
- Index choice, embedding dimensions and retrieval performance must be validated against a representative corpus before production use.
- A dedicated vector database can be reconsidered if measured workload requirements justify it.
