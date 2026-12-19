"""Application construction tests."""

from backend.app.core.config import Settings
from backend.app.main import create_app


def test_create_app_uses_given_settings() -> None:
    application = create_app(Settings(app_name="KCM Test"))

    assert application.title == "KCM Test"


def test_create_app_registers_versioned_health_route() -> None:
    application = create_app()

    assert "/api/v1/health" in application.openapi()["paths"]
    assert set(application.openapi()["paths"]) == {"/api/v1/health"}
