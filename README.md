# Enterprise AI Knowledge Agent

An enterprise-oriented knowledge assistant prototype that turns authorized internal documents into searchable context and source-cited answers using Retrieval-Augmented Generation (RAG).

> **Project status:** Initial foundation. This repository is being developed incrementally. Features described as planned are not claimed as implemented until their code and tests are present.

## Goals

- Ingest PDF and DOCX documents with traceable page/chunk metadata.
- Generate embeddings and store them in PostgreSQL with pgvector.
- Retrieve relevant content using semantic search, with room for hybrid retrieval and reranking.
- Generate grounded answers with source references through an LLM provider interface.
- Enforce document-level authorization during retrieval.
- Provide a React + TypeScript user interface and a documented FastAPI backend.

## Architecture (target)

```text
React + TypeScript
       |
       v
FastAPI — authentication, document and query APIs
       |                         |
       v                         v
Document ingestion          Question pipeline
  parse PDF/DOCX              embed question
  chunk + metadata            authorized retrieval
  generate embeddings         optional rerank
       |                         |
       +----------+--------------+
                  v
          PostgreSQL + pgvector
                  |
                  v
          LLM provider adapter
                  |
                  v
        Answer + document citations
```

The ingestion and question-answering paths are separate workflows. The target architecture is not a statement that every component is already implemented.

## Repository layout

```text
.
├── backend/              # FastAPI application and backend tests
├── frontend/             # React + TypeScript client
├── infrastructure/       # Local infrastructure configuration
├── docs/                 # Architecture, decisions and API documentation
├── scripts/              # Developer utilities
├── .env.example          # Environment variable template
├── docker-compose.yml    # Local PostgreSQL/pgvector service
└── README.md
```

## Prerequisites

- Git
- Docker Desktop (or Docker Engine) with the Compose plugin
- Python 3.11+
- Node.js 20+ and npm (for the frontend)

## Setup guide

### 1. Clone the repository

```bash
git clone https://github.com/Astrix10/enterprise-ai-knowledge-agent.git
cd enterprise-ai-knowledge-agent
```

### 2. Configure environment variables

Copy the template and update values for your local environment:

```bash
# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Never commit `.env` or real credentials. Keep provider API keys local and use a secret manager in deployed environments.

### 3. Start PostgreSQL with pgvector

```bash
docker compose up -d db
```

Check container status:

```bash
docker compose ps
```

The local database defaults are documented in `.env.example`. Change passwords before exposing the service beyond localhost.

### 4. Set up the backend

```bash
cd backend
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Start the development server (once the API package is installed):

```bash
uvicorn app.main:app --reload
```

API documentation is available at `http://127.0.0.1:8000/docs` when the backend is running.

### 5. Set up the frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite. The frontend API base URL is configured using its documented `VITE_API_BASE_URL` setting.

### 6. Run checks

Backend:

```bash
cd backend
pytest
ruff check .
```

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

Commands become available as the corresponding modules and scripts are introduced. Refer to each subproject README for its current implementation status.

## Configuration

See [`.env.example`](.env.example) for local database, API and provider configuration keys. Use placeholder values only in the template. Do not put secrets in source control, logs, screenshots or issue reports.

## Security design principles

- Authenticate users before accessing protected APIs.
- Apply document permissions in the retrieval query itself; never rely only on filtering generated answers.
- Validate upload type and size, and treat uploaded documents as untrusted input.
- Do not execute instructions found inside retrieved documents; defend against prompt injection.
- Avoid logging access tokens, provider keys or unnecessary document content.

## Documentation

- `docs/architecture/` — component and data-flow diagrams.
- `docs/adr/` — architecture decision records.
- `docs/api/` — API contracts and examples.

## Development and commit history

Work will be delivered in small, reviewable increments with tests and documentation. The intended project history is approximately **50–60 meaningful commits** as features are implemented; commits will represent real changes rather than artificial history inflation.

## License

No license has been selected yet. Until one is added, all rights are reserved by the repository owner.
