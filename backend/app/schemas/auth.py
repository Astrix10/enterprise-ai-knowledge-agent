"""Request and response contracts for account registration and login."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    """Create a new isolated workspace and its initial administrator."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=160)
    workspace_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    """Authenticate an existing user with email and password."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    """Public authenticated-user profile without credential material."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    email: EmailStr
    full_name: str
    role: str


class TokenResponse(BaseModel):
    """OAuth2-compatible bearer token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
