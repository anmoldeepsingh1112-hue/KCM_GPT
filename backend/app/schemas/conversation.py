"""Service and API DTOs for conversation data."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ConversationDTO(BaseModel):
    """Immutable conversation response data independent of ORM objects."""

    model_config = ConfigDict(frozen=True)

    id: UUID
    user_id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime
