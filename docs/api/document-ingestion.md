# Document ingestion API

Base path: `/api/v1`.

- `POST /documents/upload`: multipart field `file`; accepts PDF/DOCX; maximum size is controlled by `MAX_UPLOAD_BYTES` (10 MiB default). Returns HTTP 201 with document metadata.
- `GET /documents`: newest-first document metadata; does not return chunk text or vectors.
- `GET /documents/{document_id}`: one document summary or HTTP 404.

Errors: 413 for oversized uploads, 415 for unsupported extensions, 422 for empty/non-extractable content. Database errors roll back the transaction.

**Security:** These endpoints are unauthenticated. Keep them local-only and do not upload confidential documents until authentication, authorization, quotas, malware scanning and audit logging exist.
