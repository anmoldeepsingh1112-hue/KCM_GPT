"""Alembic environment using configured URLs and shared ORM metadata."""

from alembic import context
from sqlalchemy.engine import make_url

from backend.app.core.config import Settings
from backend.app.database.base import Base
from backend.app.database.engine import create_database_engine
from backend.app.models import Conversation, Message, User  # noqa: F401

config = context.config
target_metadata = Base.metadata


def _migration_settings() -> Settings:
    configured = Settings()
    database_url = configured.migration_database_url
    if database_url is None:
        if configured.environment.casefold() == "production":
            raise RuntimeError("KCM_MIGRATION_DATABASE_URL is required for production migrations")
        database_url = configured.database_url
    if database_url is None:
        raise RuntimeError("A database URL is required to run Alembic migrations")

    return Settings(
        environment=configured.environment,
        database_url=database_url,
        database_pool_size=configured.database_pool_size,
        database_max_overflow=configured.database_max_overflow,
        database_pool_timeout_seconds=configured.database_pool_timeout_seconds,
        database_pool_recycle_seconds=configured.database_pool_recycle_seconds,
    )


def run_migrations_offline() -> None:
    """Generate migration SQL without opening a database connection."""
    settings = _migration_settings()
    assert settings.database_url is not None
    url = make_url(settings.database_url.get_secret_value())
    context.configure(
        url=url.render_as_string(hide_password=False),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        render_as_batch=url.drivername.startswith("sqlite"),
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations on a managed connection and always dispose its engine."""
    settings = _migration_settings()
    engine = create_database_engine(settings)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
                render_as_batch=connection.dialect.name == "sqlite",
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
