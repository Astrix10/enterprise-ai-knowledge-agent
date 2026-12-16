"""Tenant administrator audit-event query endpoint."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.db.session import get_db
from app.models.audit import AuditEvent
from app.models.identity import User

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/events")
def list_audit_events(
    session: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[dict]:
    """Return the newest audit events for the current tenant; never expose other tenants."""
    events = session.scalars(
        select(AuditEvent)
        .where(AuditEvent.tenant_id == admin.tenant_id)
        .order_by(AuditEvent.created_at.desc())
        .limit(limit)
    ).all()
    return [
        {
            "id": str(event.id),
            "actor_id": str(event.actor_id) if event.actor_id else None,
            "action": event.action,
            "resource_type": event.resource_type,
            "resource_id": str(event.resource_id) if event.resource_id else None,
            "metadata": event.event_metadata,
            "created_at": event.created_at.isoformat(),
        }
        for event in events
    ]
