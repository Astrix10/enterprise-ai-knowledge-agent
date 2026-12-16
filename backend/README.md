# Backend

FastAPI service for document ingestion and grounded knowledge queries.

## Local setup

From this directory, create and activate a Python 3.11+ virtual environment, then run:

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

The API documentation is served at `http://127.0.0.1:8000/docs`.

## Checks

```bash
pytest
ruff check .
```

The service starts with a health endpoint and versioned API structure. Database-backed ingestion and LLM integrations are added in subsequent implementation increments.
