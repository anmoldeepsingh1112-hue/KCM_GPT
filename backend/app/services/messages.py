"""Message use cases with serialized per-conversation ordering."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy.orm import Session

from backend.app.models import Message
from backend.app.models.user import utc_now
from backend.app.repositories.interfaces import ConversationRepository, MessageRepository
from backend.app.schemas.message import MessageDTO
from backend.app.services.conversations import _validate_limit
from backend.app.services.errors import ConversationNotFoundError, InvalidMessageError


class MessageService:
    """Append and list messages within an owned conversation."""

    def __init__(
        self,
        session: Session,
        conversations: ConversationRepository,
        messages: MessageRepository,
    ) -> None:
        self._session = session
        self._conversations = conversations
        self._messages = messages

    def append(
        self,
        authenticated_user_id: UUID,
        conversation_id: UUID,
        role: str,
        content: str,
    ) -> MessageDTO:
        """Append a message; the caller must supply a trusted authenticated identity."""
        if role not in ("user", "assistant"):
            raise InvalidMessageError("Message role must be user or assistant")
        if not content.strip():
            raise InvalidMessageError("Message content must not be empty")

        with self._session.begin():
            conversation = self._conversations.get_owned_for_update(
                authenticated_user_id,
                conversation_id,
            )
            if conversation is None:
                raise ConversationNotFoundError("Conversation was not found")

            message = Message(
                conversation_id=conversation.id,
                sequence_number=self._messages.next_sequence(conversation.id),
                role=role,
                content=content,
            )
            self._messages.add(message)
            self._conversations.touch(conversation, utc_now())
            self._session.flush()
            result = _to_dto(message)

        return result

    def list_for_user_conversation(
        self,
        authenticated_user_id: UUID,
        conversation_id: UUID,
        after_sequence_number: int | None = None,
        limit: int = 100,
    ) -> Sequence[MessageDTO]:
        """List messages after verifying the authenticated user's ownership."""
        _validate_limit(limit)
        with self._session.begin():
            conversation = self._conversations.get_owned(
                authenticated_user_id,
                conversation_id,
            )
            if conversation is None:
                raise ConversationNotFoundError("Conversation was not found")
            results = tuple(
                _to_dto(message)
                for message in self._messages.list_for_conversation(
                    conversation.id,
                    after_sequence_number,
                    limit,
                )
            )
        return results


def _to_dto(message: Message) -> MessageDTO:
    return MessageDTO(
        id=message.id,
        conversation_id=message.conversation_id,
        sequence_number=message.sequence_number,
        role=message.role,
        content=message.content,
        created_at=message.created_at,
    )
