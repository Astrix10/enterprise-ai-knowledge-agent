"""Unit tests for password hashing and signed access tokens."""

from uuid import uuid4

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_is_not_plaintext_and_verifies() -> None:
    """Passwords are stored as one-way hashes and checked with the password utility."""
    password = "Correct-Horse-Battery-42"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("incorrect-password", hashed)


def test_access_token_contains_user_and_tenant_claims() -> None:
    """The signed token carries the identity and workspace claims."""
    user_id, tenant_id = uuid4(), uuid4()
    token = create_access_token(user_id, tenant_id, "admin")
    claims = decode_access_token(token)
    assert claims["sub"] == str(user_id)
    assert claims["tenant_id"] == str(tenant_id)
    assert claims["role"] == "admin"


def test_access_token_rejects_tampering() -> None:
    """Changing the token payload invalidates the JWT signature."""
    token = create_access_token(uuid4(), uuid4(), "member")
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token + "tampered")
