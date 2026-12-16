# Semantic embeddings and retrieval

## Embedding provider

The backend exposes an `EmbeddingProvider` protocol. Configure
`EMBEDDING_PROVIDER=sentence-transformers` to use
`sentence-transformers/all-MiniLM-L6-v2`, a local 384-dimensional sentence embedding model.
The model is loaded by the process on first provider use and may download model weights on first
startup. Keep `EMBEDDING_PROVIDER=development` for deterministic wiring and tests only; its
SHA-256-derived vectors are not semantic and must not be used to evaluate relevance.

Install the optional model dependencies with `pip install -e ".[ml]"`.

## Similarity search

`POST /api/v1/retrieval/search` embeds the question with the same configured provider and ranks
processed document chunks by pgvector cosine distance. The result contains the original chunk
text and server-owned filename, page, and chunk identifiers so a later answer generator can cite
evidence.

Example request:

```json
{
  "question": "What is the employee leave policy?",
  "top_k": 5
}
```

## Migration and re-indexing

The database migration changes the vector width from 16 to 384. Existing 16-dimensional
development vectors cannot be converted into meaningful semantic vectors, so the migration clears
them and marks the embedding column nullable. Re-upload documents after enabling the semantic
provider to populate compatible vectors. The retrieval query excludes rows without embeddings.

## Security and remaining work

This endpoint is not yet tenant-aware or authenticated. Do not expose it publicly or index
confidential documents until authentication, document-level authorization, tenant filters, and
audit logging are implemented. The endpoint returns evidence only; LLM answer generation,
citation validation, and prompt-injection defenses at the generation boundary remain separate
milestones.
