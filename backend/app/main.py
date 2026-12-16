"""FastAPI application factory and HTTP entry point.

This module deliberately keeps application construction separate from domain services so tests can
create an isolated ASGI application without starting external infrastructure.
"""

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        FastAPI: Configured application with versioned routes and service metadata.
    """
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "Enterprise document ingestion and retrieval-augmented knowledge assistance. "
            "The current release is an incremental foundation."
        ),
    )
    application.include_router(api_router, prefix=settings.api_v1_prefix)

    @application.get("/health", tags=["operations"], summary="Check service health")
    def health_check() -> dict[str, str]:
        """Return process-level health without claiming database/provider readiness."""
        return {"status": "ok", "service": settings.app_name}

    return application


app = create_app()
