"""FastAPI application factory for KCM."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from backend.app.api.v1.router import router as v1_router
from backend.app.core.config import Settings
from backend.app.database.engine import create_database_engine
from backend.app.database.session import create_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the API application without opening database connections."""
    app_settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        engine: Engine | None = None
        application.state.database_engine = None
        application.state.session_factory: sessionmaker[Session] | None = None
        try:
            if app_settings.database_url is not None:
                engine = create_database_engine(app_settings)
                application.state.database_engine = engine
                application.state.session_factory = create_session_factory(engine)
            yield
        finally:
            if engine is not None:
                engine.dispose()
            application.state.database_engine = None
            application.state.session_factory = None

    application = FastAPI(title=app_settings.app_name, lifespan=lifespan)
    application.state.database_engine = None
    application.state.session_factory = None
    application.include_router(v1_router, prefix="/api/v1")
    return application


app = create_app()
