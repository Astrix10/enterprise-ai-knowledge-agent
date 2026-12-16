# Authentication and tenant isolation

All endpoints except `/health`, `/auth/register`, and `/auth/login` require a bearer access token.

## Register a workspace

`POST /api/v1/auth/register`

```json
{
  "email": "admin@example.com",
  "full_name": "Workspace Admin",
  "workspace_name": "Acme Knowledge",
  "password": "use-a-unique-password-of-12-chars"
}
```

The first account is assigned the `admin` role and receives a tenant-specific JWT. Passwords are
hashed with Argon2; plaintext passwords are never stored or returned.

## Login and profile

- `POST /api/v1/auth/login` accepts `email` and `password`.
- `GET /api/v1/auth/me` returns the authenticated user's public profile.

Include the access token in subsequent requests:

```http
Authorization: Bearer <access_token>
```

Tokens expire after `ACCESS_TOKEN_MINUTES` (30 minutes by default). The API currently has no
refresh-token or revocation endpoint. Deactivating a user in the database immediately prevents
subsequent token use because the user record is reloaded for every request.

## Workspace members

Tenant administrators can create members with `POST /api/v1/auth/users`:

```json
{
  "email": "member@example.com",
  "full_name": "Knowledge Member",
  "password": "another-unique-password"
}
```

`GET /api/v1/auth/users` lists members in the current tenant. New member accounts receive the
`member` role. An administrator cannot create users in another tenant through this API.

## Tenant data boundaries

Document upload records both `tenant_id` and `owner_id`. List/detail/delete operations filter by
the authenticated tenant. Members can delete only documents they uploaded; tenant admins can
delete any document in their tenant. Similarity search includes a mandatory tenant filter before
ranking chunks. Cross-tenant document IDs return 404 rather than revealing that another tenant's
record exists.

Migration 0003 places pre-existing documents in a locked legacy tenant because no valid account
ownership can be inferred. They remain inaccessible to newly registered workspaces until an
administrator performs a controlled data migration.

## Production hardening still required

Use a random secret of at least 32 characters for `JWT_SECRET_KEY`; production startup token
operations reject a shorter value. Also configure HTTPS, secret rotation, login rate limits,
email verification, password reset, audit logging, backups, monitoring and a secure browser token
storage strategy before a public deployment.
