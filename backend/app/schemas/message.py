"""Service and API DTOs for message data."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MessageDTO(BaseModel):
    """Immutable message response data independent of ORM objects."""

    model_config = ConfigDict(frozen=True)

    id: UUID
    conversation_id: UUID
    sequence_number: int
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
