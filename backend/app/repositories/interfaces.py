"""Repository contracts consumed by application services."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol
from uuid import UUID

from backend.app.models import Conversation, Message, User


class UserRepository(Protocol):
    """Persistence operations for user records."""

    def get_by_id(self, user_id: UUID) -> User | None: ...

    def add(self, user: User) -> User: ...


class ConversationRepository(Protocol):
    """Persistence operations with explicit conversation ownership."""

    def get_owned(self, user_id: UUID, conversation_id: UUID) -> Conversation | None: ...

    def get_owned_for_update(
        self,
        user_id: UUID,
        conversation_id: UUID,
    ) -> Conversation | None: ...

    def list_for_user(
        self,
        user_id: UUID,
        limit: int,
        cursor: tuple[datetime, UUID] | None = None,
    ) -> Sequence[Conversation]: ...

    def add(self, conversation: Conversation) -> Conversation: ...

    def touch(self, conversation: Conversation, timestamp: datetime) -> None: ...


class MessageRepository(Protocol):
    """Persistence operations for messages in an authorized conversation."""

    def list_for_conversation(
        self,
        conversation_id: UUID,
        after_sequence_number: int | None,
        limit: int,
    ) -> Sequence[Message]: ...

    def next_sequence(self, conversation_id: UUID) -> int: ...

    def add(self, message: Message) -> Message: ...
