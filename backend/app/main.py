"""FastAPI application factory and HTTP entry point.

This module deliberately keeps application construction separate from domain services so tests can
create an isolated ASGI application without starting external infrastructure.
"""

from collections import defaultdict
from threading import Lock
from time import monotonic

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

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
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
    application.include_router(api_router, prefix=settings.api_v1_prefix)

    # A per-process safety limiter for local/single-worker deployments. Production multi-worker
    # deployments must additionally enforce limits at a shared Redis/API gateway.
    rate_windows: dict[tuple[str, str], tuple[float, int]] = {}
    rate_lock = Lock()
    limited_routes = {
        "/auth/login": (10, 60),
        "/auth/register": (5, 60),
        "/documents/upload": (12, 60),
        "/knowledge/ask": (30, 60),
    }

    @application.middleware("http")
    async def security_middleware(request: Request, call_next):
        """Apply conservative endpoint limits and baseline browser security headers."""
        route = request.url.path.removeprefix(settings.api_v1_prefix)
        limit = limited_routes.get(route)
        if limit and request.method == "POST":
            client_ip = request.client.host if request.client else "unknown"
            key = (client_ip, route)
            now = monotonic()
            max_requests, window_seconds = limit
            with rate_lock:
                window_start, count = rate_windows.get(key, (now, 0))
                if now - window_start >= window_seconds:
                    window_start, count = now, 0
                if count >= max_requests:
                    retry_after = max(1, int(window_seconds - (now - window_start)))
                    return JSONResponse(
                        status_code=429,
                        content={"detail": "Too many requests. Please retry later."},
                        headers={"Retry-After": str(retry_after)},
                    )
                rate_windows[key] = (window_start, count + 1)
                if len(rate_windows) > 10000:
                    rate_windows.clear()
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    @application.get("/health", tags=["operations"], summary="Check service health")
    def health_check() -> dict[str, str]:
        """Return process-level health without claiming database/provider readiness."""
        return {"status": "ok", "service": settings.app_name}

    return application


app = create_app()
