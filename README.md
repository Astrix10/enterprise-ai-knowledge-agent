# Enterprise AI Knowledge Agent

An enterprise-oriented knowledge assistant prototype that ingests internal documents and prepares searchable context for source-cited answers using Retrieval-Augmented Generation (RAG).

> **Project status:** The database-backed ingestion milestone is implemented. This is a development prototype, not a production-ready secure knowledge platform. Authentication, authorization, semantic embeddings, retrieval and LLM answer generation are still pending.

## Implemented

- FastAPI multipart upload endpoint for PDF and DOCX documents.
- Configurable upload-size validation and unsupported-file rejection.
- Page-aware extraction, overlapping text chunking and source metadata.
- SQLAlchemy persistence for document metadata and extracted chunks.
- PostgreSQL/pgvector Alembic migration using a 16-dimensional development vector.
- Document metadata list and detail endpoints.
- Unit tests for ingestion orchestration and model metadata.
- React + TypeScript starter workspace and GitHub Actions CI.

## Architecture

```text
React + TypeScript -> FastAPI document APIs
                         |
PDF/DOCX -> extraction -> page-aware chunking -> development embedding adapter
                         |
                SQLAlchemy transaction
                         |
                PostgreSQL + pgvector

Future: real embeddings -> authorized retrieval -> LLM provider -> cited answer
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
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

API docs: `http://127.0.0.1:8000/docs`. Upload PDF/DOCX through `POST /api/v1/documents/upload`.

### 4. Start the frontend

In a separate terminal run `cd frontend && npm install && npm run dev`.

### 5. Run checks

```bash
cd backend
pytest
ruff check .
```

## Important limitations

- Original file bytes are not retained; only metadata, extracted text and vectors are persisted.
- The deterministic SHA-256 vector adapter is for wiring/tests only; it is not semantic.
- Vector width is 16 in this milestone. A real model requires a matching migration.
- Document APIs have no authentication, tenant isolation or document-level authorization. Keep this service local and do not upload confidential documents.
- Semantic retrieval, LLM generation, object storage, malware scanning, rate limits and audit logging remain future work.

## Development history

Changes are delivered as meaningful, reviewable commits. The target of approximately 50–60 commits is a planning guideline, not a reason to manufacture commits.

## License

No license has been selected. All rights are reserved by the repository owner until a license is added.
