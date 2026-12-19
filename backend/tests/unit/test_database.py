"""Database engine and session factory tests."""

from pathlib import Path
from typing import Any
from unittest.mock import sentinel

from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.app.core.config import Settings
from backend.app.database.engine import create_database_engine
from backend.app.database.session import create_session_factory
from backend.app.main import create_app


def test_sqlite_engine_is_lazy_and_enforces_foreign_keys(tmp_path: Path) -> None:
    database_path = (tmp_path / "isolated.sqlite").as_posix()
    engine = create_database_engine(Settings(database_url=f"sqlite+pysqlite:///{database_path}"))

    try:
        assert engine.pool.checkedout() == 0
        with engine.connect() as connection:
            assert connection.scalar(text("PRAGMA foreign_keys")) == 1
    finally:
        engine.dispose()


def test_production_engine_forces_verified_tls(monkeypatch) -> None:
    engine_options: dict[str, Any] = {}

    def fake_create_engine(url, **options):
        engine_options.update(options)
        return sentinel.engine

    monkeypatch.setattr("backend.app.database.engine.create_engine", fake_create_engine)
    settings = Settings(
        environment="production",
        database_url=("postgresql+psycopg://user:password@db.example/kcm?sslmode=verify-full"),
    )

    assert create_database_engine(settings) is sentinel.engine
    assert engine_options["connect_args"] == {"sslmode": "verify-full"}
    assert engine_options["hide_parameters"] is True
    assert engine_options["echo"] is False


def test_session_factory_disables_implicit_flush_and_expires_on_commit(
    tmp_path: Path,
) -> None:
    database_path = (tmp_path / "sessions.sqlite").as_posix()
    engine = create_database_engine(Settings(database_url=f"sqlite+pysqlite:///{database_path}"))
    session_factory = create_session_factory(engine)

    try:
        assert session_factory.kw["autoflush"] is False
        assert session_factory.kw["expire_on_commit"] is True
        assert session_factory.kw["bind"] is engine
    finally:
        engine.dispose()


def test_app_lifespan_creates_lazy_engine_without_running_migrations(
    tmp_path: Path,
) -> None:
    database_path = (tmp_path / "app-lifespan.sqlite").as_posix()
    application = create_app(Settings(database_url=f"sqlite+pysqlite:///{database_path}"))

    assert application.state.database_engine is None
    with TestClient(application):
        engine = application.state.database_engine
        assert engine is not None
        assert engine.pool.checkedout() == 0
        with engine.connect() as connection:
            assert connection.exec_driver_sql("SELECT name FROM sqlite_master").all() == []

    assert application.state.database_engine is None
    assert application.state.session_factory is None
