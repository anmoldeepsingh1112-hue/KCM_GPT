"""Alembic migration tests using a disposable SQLite database per test."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect

from backend.app.core.config import Settings
from backend.app.database.engine import create_database_engine


def test_initial_migration_upgrades_and_downgrades_isolated_database(
    monkeypatch,
    tmp_path: Path,
) -> None:
    database_path = (tmp_path / "migration.sqlite").as_posix()
    database_url = f"sqlite+pysqlite:///{database_path}"
    monkeypatch.setenv("KCM_ENVIRONMENT", "test")
    monkeypatch.setenv("KCM_DATABASE_URL", database_url)
    monkeypatch.delenv("KCM_MIGRATION_DATABASE_URL", raising=False)
    config = Config(str(Path(__file__).parents[2] / "migrations" / "alembic.ini"))
    engine: Engine = create_database_engine(Settings(database_url=database_url))

    try:
        command.upgrade(config, "head")
        with engine.connect() as connection:
            inspector = inspect(connection)
            assert {"users", "conversations", "messages"}.issubset(inspector.get_table_names())
            constraints = inspector.get_unique_constraints("messages")
            assert any(
                constraint["name"] == "uq_messages_conversation_sequence"
                for constraint in constraints
            )
            indexes = inspector.get_indexes("conversations")
            assert any(
                index["name"] == "ix_conversations_user_updated_at"
                and index["column_names"] == ["user_id", "updated_at"]
                for index in indexes
            )

        command.downgrade(config, "base")
        with engine.connect() as connection:
            assert not {"users", "conversations", "messages"}.intersection(
                inspect(connection).get_table_names()
            )
    finally:
        engine.dispose()
