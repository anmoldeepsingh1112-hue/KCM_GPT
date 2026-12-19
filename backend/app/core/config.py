"""Application settings."""

from urllib.parse import parse_qs, urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-backed application settings."""

    app_name: str = "KCM"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: SecretStr | None = None
    migration_database_url: SecretStr | None = None
    database_pool_size: int = Field(default=5, ge=1, le=100)
    database_max_overflow: int = Field(default=10, ge=0, le=100)
    database_pool_timeout_seconds: int = Field(default=30, gt=0, le=300)
    database_pool_recycle_seconds: int = Field(default=1800, gt=0)

    model_config = SettingsConfigDict(
        env_prefix="KCM_",
        case_sensitive=False,
        env_file=None,
        hide_input_in_errors=True,
    )

    @model_validator(mode="after")
    def require_verified_postgresql_in_production(self) -> "Settings":
        """Require an explicit PostgreSQL URL with verified TLS in production."""
        if self.environment.casefold() != "production":
            return self

        if self.database_url is None:
            raise ValueError("KCM_DATABASE_URL is required in production")

        _validate_production_postgres_url(self.database_url, "KCM_DATABASE_URL")
        if self.migration_database_url is not None:
            _validate_production_postgres_url(
                self.migration_database_url,
                "KCM_MIGRATION_DATABASE_URL",
            )

        return self


def _validate_production_postgres_url(database_url: SecretStr, setting_name: str) -> None:
    try:
        parsed_url = urlsplit(database_url.get_secret_value())
        query = parse_qs(parsed_url.query, keep_blank_values=True)
    except ValueError as error:
        raise ValueError(f"{setting_name} is not a valid database URL") from error

    if parsed_url.scheme != "postgresql+psycopg" or not parsed_url.hostname:
        raise ValueError(f"{setting_name} must use PostgreSQL with psycopg in production")

    if parsed_url.path in ("", "/"):
        raise ValueError(f"{setting_name} must include a database name in production")

    if query.get("sslmode") != ["verify-full"]:
        raise ValueError(f"{setting_name} must set sslmode=verify-full in production")
