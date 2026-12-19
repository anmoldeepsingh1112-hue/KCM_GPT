"""FastAPI dependency for request-scoped SQLAlchemy sessions."""

from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session, sessionmaker


def get_database_session(request: Request) -> Generator[Session, None, None]:
    """Yield a request-scoped session; services own commit and rollback boundaries."""
    session_factory: sessionmaker[Session] | None = getattr(
        request.app.state, "session_factory", None
    )
    if session_factory is None:
        raise RuntimeError("Database access is not configured for this application")

    with session_factory() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise
