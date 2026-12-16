# Enterprise AI Knowledge Agent

An enterprise-oriented knowledge assistant prototype that ingests internal documents and prepares searchable context for source-cited answers using Retrieval-Augmented Generation (RAG).

> **Project status:** Database-backed PDF/DOCX ingestion, configurable embeddings and pgvector similarity retrieval are implemented. This remains a development prototype, not a production-ready secure knowledge platform. Authentication, authorization and LLM answer generation are not yet implemented.

## Implemented

- FastAPI multipart upload endpoint for PDF and DOCX documents.
- Configurable upload-size validation and unsupported-file rejection.
- Page-aware extraction, overlapping text chunking and source metadata.
- SQLAlchemy persistence for document metadata and extracted chunks.
- Configurable embedding provider: deterministic development adapter or local Sentence Transformers model.
- PostgreSQL/pgvector cosine-similarity retrieval endpoint with source metadata.
- Alembic migration to 384-dimensional vectors.
- Document metadata list and detail endpoints.
- React + TypeScript starter workspace and GitHub Actions CI.

## Architecture

```text
React + TypeScript -> FastAPI document and retrieval APIs
                         |
PDF/DOCX -> extraction -> page-aware chunking -> embedding provider
                         |                         |
                SQLAlchemy transaction       384D vectors
                         |                         |
                PostgreSQL + pgvector <- cosine similarity search
                                                    |
                                      source passages + page metadata

Future: authentication/authorization -> LLM generation -> citation validation
```

## Prerequisites

- Git, Docker with Compose, Python 3.11+, Node.js 20+ and npm.

## Setup guide

### 1. Clone and configure

```bash
git clone https://github.com/Astrix10/enterprise-ai-knowledge-agent.git
cd enterprise-ai-knowledge-agent
cp .env.example .env
```

On Windows PowerShell use `Copy-Item .env.example .env`. Keep real secrets local; never commit `.env`.

### 2. Start PostgreSQL with pgvector

```bash
docker compose up -d db
docker compose ps
```

### 3. Install, migrate and run the backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev,ml]"
alembic upgrade head
uvicorn app.main:app --reload
```

The first semantic-model use may download model weights. Set `EMBEDDING_PROVIDER=sentence-transformers` in `.env` to enable semantic embeddings; the default `development` provider is deterministic but not semantic. API docs: `http://127.0.0.1:8000/docs`.

Upload PDF/DOCX through `POST /api/v1/documents/upload`, then search with `POST /api/v1/retrieval/search`.

### 4. Start the frontend

In a separate terminal run `cd frontend && npm install && npm run dev`.

### 5. Run checks

```bash
cd backend
pytest
ruff check .
```

## Important limitations

- Existing 16-dimensional development vectors are cleared by migration 0002 because they cannot be converted into semantic 384-dimensional vectors. Re-upload documents after migration.
- Original file bytes are not retained; only metadata, extracted text and vectors are persisted.
- The deterministic SHA-256 vector adapter is for wiring/tests only; use the optional Sentence Transformers provider for semantic retrieval.
- Retrieval currently searches all indexed documents. Authentication, tenant isolation and document-level authorization are not implemented. Keep the service local and do not upload confidential documents.
- Retrieval returns evidence passages only; LLM generation and citation validation remain future work. Object storage, malware scanning, rate limits and audit logging are also pending.

## Development history

Changes are delivered as meaningful, reviewable commits. The target of approximately 50–60 commits is a planning guideline, not a reason to manufacture commits.

## License

No license has been selected. All rights are reserved by the repository owner until a license is added.
