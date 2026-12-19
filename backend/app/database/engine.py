"""Database engine construction with production-safe connection options."""

import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.exc import ArgumentError

from backend.app.core.config import Settings


def create_database_engine(settings: Settings) -> Engine:
    """Create an engine without connecting; PostgreSQL production uses verified TLS."""
    if settings.database_url is None:
        raise ValueError("KCM_DATABASE_URL is required for database access")

    try:
        url = make_url(settings.database_url.get_secret_value())
    except ArgumentError as error:
        raise ValueError("KCM_DATABASE_URL is not a valid database URL") from error

    engine_options: dict[str, object] = {
        "pool_pre_ping": True,
        "hide_parameters": True,
        "echo": False,
    }

    if url.drivername == "postgresql+psycopg":
        engine_options.update(
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_timeout=settings.database_pool_timeout_seconds,
            pool_recycle=settings.database_pool_recycle_seconds,
        )
        if settings.environment.casefold() == "production":
            engine_options["connect_args"] = {"sslmode": "verify-full"}
    elif url.drivername in ("sqlite", "sqlite+pysqlite"):
        engine_options["connect_args"] = {"check_same_thread": False}
    else:
        raise ValueError("KCM_DATABASE_URL must use postgresql+psycopg or SQLite")

    engine = create_engine(url, **engine_options)

    if url.drivername in ("sqlite", "sqlite+pysqlite"):

        @event.listens_for(engine, "connect")
        def enable_sqlite_foreign_keys(
            dbapi_connection: sqlite3.Connection,
            _connection_record: object,
        ) -> None:
            """Enable SQLite's otherwise-disabled foreign key enforcement."""
            cursor = dbapi_connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()

    return engine
