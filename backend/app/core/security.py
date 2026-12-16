"""Password hashing and signed access-token utilities."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

_password_hash = PasswordHash.recommended()
DUMMY_PASSWORD_HASH = _password_hash.hash("not-a-real-user-password")


def hash_password(password: str) -> str:
    """Hash a plaintext password using the recommended Argon2 configuration."""
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password without exposing stored hash details to callers."""
    return _password_hash.verify(password, password_hash)


def create_access_token(user_id: UUID, tenant_id: UUID, role: str) -> str:
    """Issue a short-lived JWT with identity and tenant claims."""
    settings = get_settings()
    is_production = settings.app_env.lower() in {"production", "prod"}
    if is_production and (
        len(settings.jwt_secret_key) < 32 or settings.jwt_secret_key == "dev-only-secret"
    ):
        raise RuntimeError("JWT_SECRET_KEY must contain at least 32 characters in production")
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_minutes)
    payload = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "role": role,
        "exp": expires_at,
        "iat": datetime.now(UTC),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


def decode_access_token(token: str) -> dict:
    """Validate signature, algorithm and expiry before returning token claims."""
    settings = get_settings()
    is_production = settings.app_env.lower() in {"production", "prod"}
    if is_production and (
        len(settings.jwt_secret_key) < 32 or settings.jwt_secret_key == "dev-only-secret"
    ):
        raise RuntimeError("JWT_SECRET_KEY must contain at least 32 characters in production")
    return jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])
