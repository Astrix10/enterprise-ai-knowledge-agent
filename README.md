# Enterprise AI Knowledge Agent

An enterprise-oriented knowledge assistant prototype that ingests documents, isolates customer workspaces and retrieves evidence for source-cited answers using Retrieval-Augmented Generation (RAG).

> **Project status:** Authenticated tenant-scoped document ingestion, pgvector retrieval and an optional OpenAI-compatible grounded-answer provider are implemented. This is a development prototype, not a production-ready secure knowledge platform.

## Implemented

- FastAPI multipart upload for PDF/DOCX with size/type validation.
- Page-aware extraction, overlapping chunking and 384-dimensional embeddings.
- PostgreSQL/pgvector persistence and cosine-similarity retrieval.
- Workspace registration, login, tenant administrator member management, Argon2 password hashing and signed JWT access tokens.
- Tenant-scoped document listing, details, deletion and retrieval.
- Optional LLM answer generation with evidence-only prompting and citation validation.
- Private original-document storage through local filesystem or optional S3-compatible storage.\n- Tenant-scoped audit events for registration, login, member creation and document lifecycle actions.\n- Admin UI for workspace members and recent audit activity.\n- Per-process API throttling for authentication, uploads and question generation, plus baseline security headers.\n- Alembic migrations, unit tests, React + TypeScript workspace and CI workflow.

## Architecture

```text
React + TypeScript
       |
       v
FastAPI -- JWT authentication -- tenant context
       |                                |
       +-- document upload              +-- tenant-scoped queries
       |       |                                  |
       |   extract -> chunk -> embed              |
       |       |                                  |
       +---- PostgreSQL + pgvector <--------------+
                         |
                  cosine retrieval
                         |
                 authorized passages
                         |
                  RAG prompt builder
                         |
                 optional LLM provider
                         |
             answer + validated citations
```

## Prerequisites

Git, Docker Compose, Python 3.11+, Node.js 20+ and npm.

## Setup

1. Clone the repository and create a local environment file:

```bash
git clone https://github.com/Astrix10/enterprise-ai-knowledge-agent.git
cd enterprise-ai-knowledge-agent
cp .env.example .env
```

On Windows PowerShell use `Copy-Item .env.example .env`. Replace `JWT_SECRET_KEY` with a long random secret before any shared deployment. Never commit `.env`.

2. Start PostgreSQL with pgvector:

```bash
docker compose up -d db
```

3. Install and run the backend:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev,ml,llm]"
alembic upgrade head
uvicorn app.main:app --reload
```

The semantic embedding model may download weights on first use. To enable it, set
`EMBEDDING_PROVIDER=sentence-transformers`. To enable LLM answers, set
`LLM_PROVIDER=openai`, `LLM_API_KEY`, and `LLM_MODEL`. An OpenAI-compatible custom endpoint
can be supplied using `LLM_BASE_URL`. Both integrations are configurable; credentials remain local.

4. Register a workspace at `POST /api/v1/auth/register`, then send the returned token as
`Authorization: Bearer <token>`. Upload documents, retrieve evidence and ask questions through
the endpoints documented at `http://127.0.0.1:8000/docs`.

5. Start the frontend separately with `cd frontend && npm install && npm run dev`.

## API workflow

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Create workspace and initial admin |
| POST | `/api/v1/auth/login` | Obtain JWT access token |
| GET | `/api/v1/auth/me` | Current user profile |
| POST | `/api/v1/auth/users` | Create a tenant member (admin only) |
| GET | `/api/v1/auth/users` | List tenant members (admin only) |\n| GET | `/api/v1/audit/events` | List tenant audit events (admin only) |
| POST | `/api/v1/documents/upload` | Upload PDF/DOCX |
| GET | `/api/v1/documents` | List tenant documents |
| GET | `/api/v1/documents/{id}` | Read tenant document metadata |
| DELETE | `/api/v1/documents/{id}` | Delete owned/admin-accessible document |
| POST | `/api/v1/retrieval/search` | Tenant-scoped evidence search |
| POST | `/api/v1/knowledge/ask` | Generate answer with validated citations |

## Migrations and tests

```bash
cd backend
alembic upgrade head
pytest
ruff check .
```

Migration 0002 clears old 16-dimensional vectors before switching to 384 dimensions. Migration
0003 creates tenant/user tables and places existing documents into a locked legacy workspace.
Newly registered tenants cannot see those legacy documents. Re-upload or perform an audited
administrative data migration to make old documents available in a new workspace.

## Security and known limitations

- JWT signing uses a development-only fallback secret. Set a cryptographically random
  `JWT_SECRET_KEY` before deployment and plan key rotation.
- Tenant filters are applied in document and vector retrieval queries. This prototype has no
  refresh tokens, password reset, email verification, SSO, invite workflow or admin UI.
- The LLM adapter is disabled by default. Generated responses must be reviewed for consequential
  decisions; citations establish retrieved evidence, not factual correctness.
- Original file bytes are not retained. Malware scanning, object storage, quotas, rate limiting,
  audit logging, secrets management and end-to-end database tests remain outstanding.
- The frontend now supports registration/login, document upload/list/delete and source-cited question submission.

## License

No license has been selected. All rights are reserved by the repository owner until a license is added.
