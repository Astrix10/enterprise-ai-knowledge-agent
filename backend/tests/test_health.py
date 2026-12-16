"""HTTP contract tests for process-level health endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_health_reports_service_name() -> None:
    """The root health endpoint should identify the running service."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "Enterprise AI Knowledge Agent"


def test_versioned_health_endpoint_is_available() -> None:
    """The versioned API should expose a lightweight health contract."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
