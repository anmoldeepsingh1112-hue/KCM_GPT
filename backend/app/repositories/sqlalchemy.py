"""SQLAlchemy implementations of the database repository contracts."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from backend.app.models import Conversation, Message, User


class SqlAlchemyUserRepository:
    """User queries using a caller-owned session and transaction."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: UUID) -> User | None:
        return self._session.get(User, user_id)

    def add(self, user: User) -> User:
        self._session.add(user)
        return user


class SqlAlchemyConversationRepository:
    """Conversation queries scoped to an explicit user identity."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_owned(self, user_id: UUID, conversation_id: UUID) -> Conversation | None:
        statement = select(Conversation).where(
            Conversation.user_id == user_id,
            Conversation.id == conversation_id,
        )
        return self._session.scalar(statement)

    def get_owned_for_update(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> Conversation | None:
        statement = (
            select(Conversation)
            .where(
                Conversation.user_id == user_id,
                Conversation.id == conversation_id,
            )
            .with_for_update()
        )
        return self._session.scalar(statement)

    def list_for_user(
        self,
        user_id: UUID,
        limit: int,
        cursor: tuple[datetime, UUID] | None = None,
    ) -> list[Conversation]:
        statement = select(Conversation).where(Conversation.user_id == user_id)
        if cursor is not None:
            cursor_updated_at, cursor_id = cursor
            statement = statement.where(
                or_(
                    Conversation.updated_at < cursor_updated_at,
                    and_(
                        Conversation.updated_at == cursor_updated_at,
                        Conversation.id > cursor_id,
                    ),
                )
            )
        statement = statement.order_by(Conversation.updated_at.desc(), Conversation.id.asc())
        statement = statement.limit(limit)
        return list(self._session.scalars(statement).all())

    def add(self, conversation: Conversation) -> Conversation:
        self._session.add(conversation)
        return conversation

    def touch(self, conversation: Conversation, timestamp: datetime) -> None:
        conversation.updated_at = timestamp


class SqlAlchemyMessageRepository:
    """Message queries ordered by the unique per-conversation sequence."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def list_for_conversation(
        self,
        conversation_id: UUID,
        after_sequence_number: int | None,
        limit: int,
    ) -> list[Message]:
        statement = select(Message).where(Message.conversation_id == conversation_id)
        if after_sequence_number is not None:
            statement = statement.where(Message.sequence_number > after_sequence_number)
        statement = statement.order_by(Message.sequence_number.asc()).limit(limit)
        return list(self._session.scalars(statement).all())

    def next_sequence(self, conversation_id: UUID) -> int:
        statement = select(func.coalesce(func.max(Message.sequence_number), 0) + 1).where(
            Message.conversation_id == conversation_id
        )
        return int(self._session.scalar(statement) or 1)

    def add(self, message: Message) -> Message:
        self._session.add(message)
        return message
