"""Workspace user-management contracts."""

from pydantic import BaseModel, EmailStr, Field


class CreateMemberRequest(BaseModel):
    """Create a standard member inside the administrator's current tenant."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=12, max_length=128)
