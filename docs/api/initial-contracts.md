# Initial API contracts

The current API exposes process-level liveness endpoints only.

| Method | Path | Purpose | Status |
| --- | --- | --- | --- |
| GET | `/health` | Process liveness and service name | Implemented |
| GET | `/api/v1/health` | Versioned API liveness | Implemented |

Document upload, authentication and question-answering routes are not yet implemented. Do not build clients against those planned endpoints until their request/response schemas and authorization behavior are added and tested.

## Health semantics

A successful health response means the API process can serve requests. It does not prove PostgreSQL, embedding provider or LLM provider readiness.
