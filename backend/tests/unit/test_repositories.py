"""Repository behavior tests using isolated temporary SQLite databases."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from backend.app.core.config import Settings
from backend.app.database.base import Base
from backend.app.database.engine import create_database_engine
from backend.app.models import Conversation, Message, User
from backend.app.repositories.sqlalchemy import (
    SqlAlchemyConversationRepository,
    SqlAlchemyMessageRepository,
    SqlAlchemyUserRepository,
)


@pytest.fixture
def repository_engine(tmp_path: Path) -> Iterator[Engine]:
    """Create and dispose a schema isolated to one repository test."""
    database_path = (tmp_path / "repositories.sqlite").as_posix()
    engine = create_database_engine(Settings(database_url=f"sqlite+pysqlite:///{database_path}"))
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_conversation_repository_enforces_owner_scope(repository_engine: Engine) -> None:
    with Session(repository_engine) as session, session.begin():
        owner = User()
        other_user = User()
        conversation = Conversation(user=owner, title="Owned")
        session.add_all([owner, other_user])
        session.flush()
        repository = SqlAlchemyConversationRepository(session)

        assert repository.get_owned(owner.id, conversation.id) is conversation
        assert repository.get_owned(other_user.id, conversation.id) is None
        assert repository.get_owned_for_update(owner.id, conversation.id) is conversation
        assert repository.list_for_user(owner.id, limit=10) == [conversation]


def test_message_repository_uses_sequence_order_and_cursor(repository_engine: Engine) -> None:
    with Session(repository_engine) as session, session.begin():
        user = User()
        conversation = Conversation(user=user)
        conversation.messages.extend(
            [
                Message(sequence_number=2, role="assistant", content="Second"),
                Message(sequence_number=1, role="user", content="First"),
            ]
        )
        session.add(user)
        session.flush()
        repository = SqlAlchemyMessageRepository(session)

        assert repository.next_sequence(conversation.id) == 3
        assert [
            message.sequence_number
            for message in repository.list_for_conversation(conversation.id, None, 10)
        ] == [1, 2]
        assert [
            message.sequence_number
            for message in repository.list_for_conversation(conversation.id, 1, 10)
        ] == [2]


def test_repository_does_not_commit_its_callers_transaction(repository_engine: Engine) -> None:
    user = User()
    with Session(repository_engine) as session:
        SqlAlchemyUserRepository(session).add(user)
        session.flush()
        session.rollback()

    with Session(repository_engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 0
