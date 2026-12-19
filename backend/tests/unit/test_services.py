"""Service behavior and transaction tests with isolated SQLite databases."""

from collections.abc import Iterator
from pathlib import Path
from uuid import UUID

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
from backend.app.schemas.conversation import ConversationDTO
from backend.app.schemas.message import MessageDTO
from backend.app.services.conversations import ConversationService
from backend.app.services.errors import ConversationNotFoundError, InvalidMessageError
from backend.app.services.messages import MessageService


@pytest.fixture
def service_engine(tmp_path: Path) -> Iterator[Engine]:
    """Create a fresh, disposable schema for one service test."""
    database_path = (tmp_path / "services.sqlite").as_posix()
    engine = create_database_engine(Settings(database_url=f"sqlite+pysqlite:///{database_path}"))
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


def _create_user(engine: Engine) -> UUID:
    with Session(engine) as session, session.begin():
        user = User()
        session.add(user)
        session.flush()
        user_id = user.id
    return user_id


def test_services_create_and_return_dtos_in_sequence(service_engine: Engine) -> None:
    user_id = _create_user(service_engine)

    with Session(service_engine) as session:
        conversation_service = ConversationService(
            session,
            SqlAlchemyUserRepository(session),
            SqlAlchemyConversationRepository(session),
        )
        message_service = MessageService(
            session,
            SqlAlchemyConversationRepository(session),
            SqlAlchemyMessageRepository(session),
        )

        conversation = conversation_service.create_for_user(user_id, "P1 design")
        first = message_service.append(user_id, conversation.id, "user", "Question")
        second = message_service.append(user_id, conversation.id, "assistant", "Answer")
        messages = message_service.list_for_user_conversation(user_id, conversation.id)

    assert isinstance(conversation, ConversationDTO)
    assert isinstance(first, MessageDTO)
    assert isinstance(second, MessageDTO)
    assert [message.sequence_number for message in messages] == [1, 2]
    assert [message.content for message in messages] == ["Question", "Answer"]


def test_message_service_hides_non_owned_conversation(service_engine: Engine) -> None:
    owner_id = _create_user(service_engine)
    other_user_id = _create_user(service_engine)

    with Session(service_engine) as session:
        conversation = ConversationService(
            session,
            SqlAlchemyUserRepository(session),
            SqlAlchemyConversationRepository(session),
        ).create_for_user(owner_id)
        messages = MessageService(
            session,
            SqlAlchemyConversationRepository(session),
            SqlAlchemyMessageRepository(session),
        )

        with pytest.raises(ConversationNotFoundError):
            messages.append(other_user_id, conversation.id, "user", "unauthorized")

        with pytest.raises(ConversationNotFoundError):
            messages.list_for_user_conversation(other_user_id, conversation.id)

    with Session(service_engine) as session:
        assert session.scalar(select(func.count()).select_from(Message)) == 0


def test_invalid_message_is_rejected_before_persistence(service_engine: Engine) -> None:
    user_id = _create_user(service_engine)

    with Session(service_engine) as session:
        conversation = ConversationService(
            session,
            SqlAlchemyUserRepository(session),
            SqlAlchemyConversationRepository(session),
        ).create_for_user(user_id)
        messages = MessageService(
            session,
            SqlAlchemyConversationRepository(session),
            SqlAlchemyMessageRepository(session),
        )

        with pytest.raises(InvalidMessageError):
            messages.append(user_id, conversation.id, "system", "not allowed")
        with pytest.raises(InvalidMessageError):
            messages.append(user_id, conversation.id, "user", "  ")

    with Session(service_engine) as session:
        assert session.scalar(select(func.count()).select_from(Message)) == 0


def test_service_exception_rolls_back_repository_add(service_engine: Engine) -> None:
    user_id = _create_user(service_engine)

    class FailingConversationRepository(SqlAlchemyConversationRepository):
        def add(self, conversation: Conversation) -> Conversation:
            super().add(conversation)
            raise RuntimeError("simulated service failure")

    with Session(service_engine) as session:
        service = ConversationService(
            session,
            SqlAlchemyUserRepository(session),
            FailingConversationRepository(session),
        )
        with pytest.raises(RuntimeError, match="simulated service failure"):
            service.create_for_user(user_id)

    with Session(service_engine) as session:
        assert session.scalar(select(func.count()).select_from(Conversation)) == 0
