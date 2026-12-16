# Local development runbook

Run commands from the repository root unless noted.

## 1. Environment

Copy `.env.example` to `.env`. Replace the development database password with a local value. Do not commit `.env`.

## 2. Database

```bash
docker compose up -d db
docker compose ps
```

The database port is bound to localhost. The init script enables the pgvector extension.

## 3. Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the generated OpenAPI page.

## 4. Frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## 5. Checks

```bash
cd backend
pytest
ruff check .
```

In a separate terminal:

```bash
cd frontend
npm run typecheck
npm run build
```

## Known limitations

The backend does not yet persist uploaded files, connect to PostgreSQL at runtime, authenticate users, or invoke an LLM. The UI is a visual foundation and does not submit questions. These are deliberate next implementation milestones, not hidden operational requirements.
