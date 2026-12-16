"""Workspace registration, login and current-user endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_admin
from app.core.config import get_settings
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    create_access_token,
    hash_password,
    verify_password,
)
from app.db.session import get_db
from app.models.identity import Tenant, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.schemas.team import CreateMemberRequest
from app.services.audit import record_audit_event

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    request: RegisterRequest,
    session: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    """Create a new tenant and its first administrator; public signup is tenant-isolated."""
    email = str(request.email).lower()
    if session.scalar(select(User.id).where(User.email == email)) is not None:
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    tenant = Tenant(name=request.workspace_name.strip())
    session.add(tenant)
    session.flush()
    user = User(
        tenant_id=tenant.id,
        email=email,
        full_name=request.full_name.strip(),
        password_hash=hash_password(request.password),
        role="admin",
    )
    session.add(user)
    session.flush()
    record_audit_event(
        session, tenant_id=tenant.id, actor_id=user.id,
        action="workspace.registered", resource_type="tenant", resource_id=tenant.id,
    )
    session.commit()
    session.refresh(user)
    settings = get_settings()
    token = create_access_token(user.id, user.tenant_id, user.role)
    return TokenResponse(
        access_token=token,
        expires_in=settings.access_token_minutes * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
def login(
    request: LoginRequest,
    session: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    """Authenticate with a generic failure response to avoid account enumeration."""
    email = str(request.email).lower()
    user = session.scalar(select(User).where(User.email == email))
    password_hash = user.password_hash if user is not None else DUMMY_PASSWORD_HASH
    valid = verify_password(request.password, password_hash)
    if user is None or not valid or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    record_audit_event(
        session, tenant_id=user.tenant_id, actor_id=user.id,
        action="auth.login", resource_type="user", resource_id=user.id,
    )
    session.commit()
    settings = get_settings()
    return TokenResponse(
        access_token=create_access_token(user.id, user.tenant_id, user.role),
        expires_in=settings.access_token_minutes * 60,
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def current_user(user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    """Return the profile associated with the validated bearer token."""
    return UserResponse.model_validate(user)


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_workspace_member(
    request: CreateMemberRequest,
    session: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
) -> UserResponse:
    """Create a standard member inside the current administrator's tenant."""
    email = str(request.email).lower()
    if session.scalar(select(User.id).where(User.email == email)) is not None:
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    member = User(
        tenant_id=admin.tenant_id,
        email=email,
        full_name=request.full_name.strip(),
        password_hash=hash_password(request.password),
        role="member",
    )
    session.add(member)
    session.flush()
    record_audit_event(
        session, tenant_id=admin.tenant_id, actor_id=admin.id,
        action="workspace.member_created", resource_type="user", resource_id=member.id,
    )
    session.commit()
    session.refresh(member)
    return UserResponse.model_validate(member)


@router.get("/users", response_model=list[UserResponse])
def list_workspace_members(
    session: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
) -> list[UserResponse]:
    """List members of the administrator's workspace without credential data."""
    members = session.scalars(
        select(User).where(User.tenant_id == admin.tenant_id).order_by(User.created_at.asc())
    ).all()
    return [UserResponse.model_validate(member) for member in members]
