"""Conversation use cases with service-owned transactions."""

from collections.abc import Sequence
from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from backend.app.models import Conversation
from backend.app.repositories.interfaces import ConversationRepository, UserRepository
from backend.app.schemas.conversation import ConversationDTO
from backend.app.services.errors import UserNotFoundError


class ConversationService:
    """Use cases over repositories; user IDs must come from authenticated identity."""

    def __init__(
        self,
        session: Session,
        users: UserRepository,
        conversations: ConversationRepository,
    ) -> None:
        self._session = session
        self._users = users
        self._conversations = conversations

    def create_for_user(
        self,
        authenticated_user_id: UUID,
        title: str | None = None,
    ) -> ConversationDTO:
        """Create a conversation for a trusted authenticated principal."""
        if title is not None and len(title) > 200:
            raise ValueError("Conversation title must be at most 200 characters")

        with self._session.begin():
            user = self._users.get_by_id(authenticated_user_id)
            if user is None:
                raise UserNotFoundError("Authenticated user record was not found")

            conversation = Conversation(user_id=authenticated_user_id, title=title)
            self._conversations.add(conversation)
            self._session.flush()
            result = _to_dto(conversation)

        return result

    def list_for_user(
        self,
        authenticated_user_id: UUID,
        limit: int = 50,
        cursor: tuple[datetime, UUID] | None = None,
    ) -> Sequence[ConversationDTO]:
        """List conversations only for a trusted authenticated principal."""
        _validate_limit(limit)
        with self._session.begin():
            if self._users.get_by_id(authenticated_user_id) is None:
                raise UserNotFoundError("Authenticated user record was not found")
            results = tuple(
                _to_dto(conversation)
                for conversation in self._conversations.list_for_user(
                    authenticated_user_id,
                    limit,
                    cursor,
                )
            )
        return results


def _validate_limit(limit: int) -> None:
    if not 1 <= limit <= 100:
        raise ValueError("Page limit must be between 1 and 100")


def _to_dto(conversation: Conversation) -> ConversationDTO:
    return ConversationDTO(
        id=conversation.id,
        user_id=conversation.user_id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )
