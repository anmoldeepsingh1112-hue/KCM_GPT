"""Initial ORM schema tests using only isolated temporary SQLite databases."""

from collections.abc import Iterator
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import Engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.config import Settings
from backend.app.database.base import Base
from backend.app.database.engine import create_database_engine
from backend.app.models import Conversation, Message, User


@pytest.fixture
def model_engine(tmp_path: Path) -> Iterator[Engine]:
    """Create a fresh, disposable schema for one model test."""
    database_path = (tmp_path / "models.sqlite").as_posix()
    engine = create_database_engine(Settings(database_url=f"sqlite+pysqlite:///{database_path}"))
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


def _create_conversation(engine: Engine) -> UUID:
    with Session(engine) as session, session.begin():
        user = User()
        conversation = Conversation(user=user, title="A conversation")
        session.add(user)
        session.flush()
        conversation_id = conversation.id
    return conversation_id


def test_initial_model_metadata_contains_expected_tables() -> None:
    assert set(Base.metadata.tables) == {"users", "conversations", "messages"}


def test_models_persist_owner_and_ordered_messages(model_engine: Engine) -> None:
    with Session(model_engine) as session, session.begin():
        user = User()
        conversation = Conversation(user=user, title="A conversation")
        conversation.messages.extend(
            [
                Message(sequence_number=1, role="user", content="Hello"),
                Message(sequence_number=2, role="assistant", content="Hi"),
            ]
        )
        session.add(user)
        session.flush()
        user_id = user.id

    with Session(model_engine) as session:
        messages = session.scalars(
            select(Message).order_by(Message.conversation_id, Message.sequence_number)
        ).all()
        saved_conversation = session.scalar(select(Conversation))

    assert saved_conversation is not None
    assert saved_conversation.user_id == user_id
    assert [message.sequence_number for message in messages] == [1, 2]
    assert [message.role for message in messages] == ["user", "assistant"]


@pytest.mark.parametrize(
    "sequence_number,role,content",
    [
        (0, "user", "Hello"),
        (1, "system", "Hello"),
        (1, "user", ""),
    ],
)
def test_message_checks_reject_invalid_values(
    model_engine: Engine,
    sequence_number: int,
    role: str,
    content: str,
) -> None:
    conversation_id = _create_conversation(model_engine)

    with pytest.raises(IntegrityError):
        with Session(model_engine) as session, session.begin():
            session.add(
                Message(
                    conversation_id=conversation_id,
                    sequence_number=sequence_number,
                    role=role,
                    content=content,
                )
            )
            session.flush()


def test_message_sequence_is_unique_per_conversation(model_engine: Engine) -> None:
    conversation_id = _create_conversation(model_engine)

    with pytest.raises(IntegrityError):
        with Session(model_engine) as session, session.begin():
            session.add_all(
                [
                    Message(
                        conversation_id=conversation_id,
                        sequence_number=1,
                        role="user",
                        content="First",
                    ),
                    Message(
                        conversation_id=conversation_id,
                        sequence_number=1,
                        role="assistant",
                        content="Duplicate order",
                    ),
                ]
            )
            session.flush()
