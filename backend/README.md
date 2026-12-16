# Backend

FastAPI service for authenticated document ingestion, tenant-isolated vector retrieval and grounded knowledge answers.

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
pip install -e ".[dev,ml,llm]"
alembic upgrade head
uvicorn app.main:app --reload
```

Set `EMBEDDING_PROVIDER=sentence-transformers` for local semantic embeddings. The first use may
download model weights. Set `LLM_PROVIDER=openai`, `LLM_API_KEY`, and `LLM_MODEL` to enable
source-cited answer generation. Never commit real secrets. Replace the development JWT secret
before deploying anywhere outside a local environment.

## API workflow

1. Register a workspace administrator with `POST /api/v1/auth/register`.
2. Sign in with `POST /api/v1/auth/login` and copy the returned bearer token.
3. Send `Authorization: Bearer <token>` for all document and retrieval routes.
4. Upload PDF/DOCX using `POST /api/v1/documents/upload`.
5. Administrators can create/list workspace members with `POST /api/v1/auth/users` and `GET /api/v1/auth/users`.
6. List documents with `GET /api/v1/documents`.
7. Search evidence with `POST /api/v1/retrieval/search`.
8. Ask a grounded question with `POST /api/v1/knowledge/ask`.

OpenAPI docs: `http://127.0.0.1:8000/docs`.

## Migrations

`alembic upgrade head` applies:
- 0001: document and chunk tables plus pgvector.
- 0002: vector width change from 16 to 384; old development vectors are cleared.
- 0003: tenant/user identity and tenant ownership for documents. Existing documents are placed
  into a locked legacy workspace and are not visible to newly registered tenants.

## Checks

```bash
pytest
ruff check .
alembic history
```

## Security boundary and limitations

- Passwords are Argon2-hashed. Access tokens are signed JWTs with a 30-minute default lifetime.
- Every document list/detail/delete and vector-search operation applies the authenticated tenant ID.
  Tenant administrators can delete any tenant document; members can delete only their own.
- New self-service registrations create separate tenants. Admins can create member accounts in
  their own tenant. Password reset, refresh-token, invite-email, SSO and role editing are not yet
  implemented.
- Existing documents in the legacy tenant require a controlled data migration to a real tenant.
- The OpenAI-compatible answer adapter is optional and disabled by default. Answers are generated
  from retrieved passages only; unsupported citations are rejected. LLM output still requires
  human review for high-impact decisions.
- Original upload bytes are not retained. Malware scanning, object storage, quotas, rate limiting,
  audit events, key rotation and comprehensive integration tests remain future work.
