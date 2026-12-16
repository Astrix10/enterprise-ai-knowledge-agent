# Frontend application

React + TypeScript single-page application for the Enterprise AI Knowledge Agent.

## Requirements

- Node.js 20+
- npm
- The FastAPI backend and PostgreSQL/pgvector service

## Local setup

Start the backend first (see the repository root README), then from this directory:

```bash
npm install
npm run dev
```

Vite serves the interface at `http://127.0.0.1:5173`. The API defaults to
`http://127.0.0.1:8000/api/v1`. To use another backend URL, create a frontend `.env` file:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Ensure the backend `CORS_ORIGINS` setting includes the frontend origin.

## User workflow

1. Register a workspace or sign in.
2. Upload PDF/DOCX files into the authenticated workspace.
3. Review and delete workspace documents.
4. Ask a question and review the returned source filename, page and chunk citations.
5. Sign out to clear the local browser access token.

The access token is held in browser local storage for this development prototype. Use HTTPS and
a hardened token/session strategy before production deployment.

## Validation

```bash
npm run typecheck
npm run build
```

## Current limitations

- The interface uses the real authenticated backend endpoints; it does not fabricate sample
  citations or documents.
- Source-cited answer generation requires the backend's optional LLM provider to be configured.
- Workspace member administration is available through the API but does not yet have a frontend
  management screen.
