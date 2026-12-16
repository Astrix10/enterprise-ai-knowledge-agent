# Backend

FastAPI service for document ingestion and grounded knowledge queries.

## Local setup

From the repository root, copy `.env.example` to `.env` and start PostgreSQL with pgvector:

```bash
docker compose up -d db
```

Then from this directory:

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. Upload PDF/DOCX files using `POST /api/v1/documents/upload`.

## Checks

```bash
pytest
ruff check .
alembic history
```

## Current limitations

- Original file bytes are not retained; metadata, extracted text chunks and development vectors are stored.
- The deterministic embedding adapter is not semantic and must be replaced before relevance evaluation.
- Document endpoints are unauthenticated and intended only for local development.
- Vector dimension is fixed at 16; a production embedding model requires a coordinated schema migration.
