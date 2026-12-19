"""Application service errors."""


class UserNotFoundError(LookupError):
    """Raised when the trusted user identity has no persisted user record."""


class ConversationNotFoundError(LookupError):
    """Raised for missing or non-owned conversations without revealing ownership."""


class InvalidMessageError(ValueError):
    """Raised for message content or role rejected by service policy."""
