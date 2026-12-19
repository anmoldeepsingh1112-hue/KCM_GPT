"""PostgreSQL-only message ordering test against a guarded disposable database."""

import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from backend.app.core.config import Settings
from backend.app.database.engine import create_database_engine
from backend.app.models import Conversation, Message, User
from backend.app.repositories.sqlalchemy import (
    SqlAlchemyConversationRepository,
    SqlAlchemyMessageRepository,
)
from backend.app.services.messages import MessageService


@pytest.fixture
def postgres_engine(monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    """Require a local, empty database explicitly dedicated to integration tests."""
    raw_url = os.environ.get("KCM_TEST_DATABASE_URL")
    if raw_url is None:
        pytest.skip("KCM_TEST_DATABASE_URL is not configured")

    url = make_url(raw_url)
    if (
        url.drivername != "postgresql+psycopg"
        or url.host not in {"localhost", "127.0.0.1", "::1"}
        or url.database != "kcm_test"
        or url.username != "kcm_test"
    ):
        pytest.fail("PostgreSQL integration tests require local kcm_test database credentials")

    monkeypatch.setenv("KCM_ENVIRONMENT", "test")
    monkeypatch.setenv("KCM_DATABASE_URL", raw_url)
    monkeypatch.delenv("KCM_MIGRATION_DATABASE_URL", raising=False)

    engine = create_database_engine(Settings(environment="test", database_url=raw_url))
    config = Config(str(Path(__file__).parents[2] / "migrations" / "alembic.ini"))
    migrated = False
    try:
        with engine.connect() as connection:
            database_name, role_name = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()
            if database_name != "kcm_test" or role_name != "kcm_test":
                pytest.fail("PostgreSQL integration tests connected to an unexpected database")
            existing_tables = set(inspect(connection).get_table_names()) - {"alembic_version"}
            if existing_tables:
                pytest.fail("PostgreSQL integration database must be empty before tests")

        command.upgrade(config, "head")
        migrated = True
        yield engine
    finally:
        try:
            if migrated:
                command.downgrade(config, "base")
        finally:
            engine.dispose()


def test_concurrent_appends_get_unique_ordered_sequences(postgres_engine: Engine) -> None:
    append_count = 24
    with Session(postgres_engine) as session, session.begin():
        user = User()
        conversation = Conversation(user=user, title="Concurrent append test")
        session.add(user)
        session.flush()
        user_id = user.id
        conversation_id = conversation.id

    def append(index: int) -> int:
        with Session(postgres_engine) as session:
            service = MessageService(
                session,
                SqlAlchemyConversationRepository(session),
                SqlAlchemyMessageRepository(session),
            )
            result = service.append(
                user_id,
                conversation_id,
                "user",
                f"Concurrent message {index}",
            )
            return result.sequence_number

    with ThreadPoolExecutor(max_workers=8) as executor:
        sequence_numbers = list(executor.map(append, range(append_count)))

    with Session(postgres_engine) as session:
        saved_messages = session.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.sequence_number)
        ).all()

    assert sorted(sequence_numbers) == list(range(1, append_count + 1))
    assert [message.sequence_number for message in saved_messages] == list(
        range(1, append_count + 1)
    )
