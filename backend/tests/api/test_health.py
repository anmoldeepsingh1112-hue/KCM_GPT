"""Synchronous health API tests."""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_response() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unversioned_health_path_is_unknown() -> None:
    response = client.get("/health")

    assert response.status_code == 404


def test_unknown_api_path_is_404() -> None:
    response = client.get("/api/v1/missing")

    assert response.status_code == 404
