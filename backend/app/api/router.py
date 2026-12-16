"""Aggregate versioned HTTP routers in one place."""

from fastapi import APIRouter

from app.api.routes.answers import router as answers_router
from app.api.routes.audit import router as audit_router
from app.api.routes.auth import router as auth_router
from app.api.routes.documents import router as documents_router
from app.api.routes.health import router as health_router
from app.api.routes.retrieval import router as retrieval_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(audit_router)
api_router.include_router(documents_router)
api_router.include_router(retrieval_router)
api_router.include_router(answers_router)
