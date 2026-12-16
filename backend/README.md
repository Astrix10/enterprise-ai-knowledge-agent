# Backend

FastAPI service for document ingestion and pgvector similarity retrieval.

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
pip install -e ".[dev,ml]"
alembic upgrade head
uvicorn app.main:app --reload
```

Set `EMBEDDING_PROVIDER=sentence-transformers` in the root `.env` file to use the local
`all-MiniLM-L6-v2` semantic model. Its first use may download model weights. The default
`development` provider creates deterministic, non-semantic vectors.

Open `http://127.0.0.1:8000/docs`. Upload PDF/DOCX files using
`POST /api/v1/documents/upload`, then retrieve relevant passages with
`POST /api/v1/retrieval/search`.

## Checks

```bash
pytest
ruff check .
alembic history
```

## Current limitations

- Migration 0002 changes vectors from 16 to 384 dimensions and clears incompatible development
  vectors. Re-upload documents after migrating.
- Original file bytes are not retained; metadata, extracted text chunks and vectors are stored.
- Retrieval is not authenticated or tenant-aware and currently searches every indexed document.
  Keep this service local and do not upload confidential documents.
- The retrieval API returns evidence passages; LLM answer generation and citation validation are
  not yet implemented.
