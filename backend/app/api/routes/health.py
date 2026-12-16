"""Operational health route for load balancers and local checks."""

from fastapi import APIRouter

router = APIRouter(tags=["operations"])


@router.get("/health", summary="Check API health")
def health() -> dict[str, str]:
    """Report process liveness only; dependency readiness is checked separately."""
    return {"status": "ok"}
