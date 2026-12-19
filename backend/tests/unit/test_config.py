"""Settings behavior tests."""

import pytest

from backend.app.core.config import Settings


@pytest.fixture(autouse=True)
def clear_settings_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep settings tests independent of the caller's KCM configuration."""
    for variable in (
        "KCM_APP_NAME",
        "KCM_ENVIRONMENT",
        "KCM_LOG_LEVEL",
        "KCM_DATABASE_URL",
        "KCM_MIGRATION_DATABASE_URL",
        "KCM_DATABASE_POOL_SIZE",
        "KCM_DATABASE_MAX_OVERFLOW",
        "KCM_DATABASE_POOL_TIMEOUT_SECONDS",
        "KCM_DATABASE_POOL_RECYCLE_SECONDS",
    ):
        monkeypatch.delenv(variable, raising=False)


def test_settings_defaults() -> None:
    settings = Settings()

    assert settings.app_name == "KCM"
    assert settings.environment == "development"
    assert settings.log_level == "INFO"
    assert settings.database_url is None
    assert settings.database_pool_size == 5


def test_database_url_is_redacted() -> None:
    password = "db-password-never-display"
    settings = Settings(database_url=f"postgresql+psycopg://user:{password}@db.example/kcm")

    assert password not in repr(settings)
    assert password not in str(settings)


def test_production_requires_database_url() -> None:
    with pytest.raises(ValueError, match="KCM_DATABASE_URL is required"):
        Settings(environment="production")


@pytest.mark.parametrize(
    "database_url",
    (
        "sqlite:///./kcm.db",
        "postgresql+psycopg://user:password@db.example/kcm?sslmode=require",
        "postgresql+psycopg://user:password@db.example/kcm",
    ),
)
def test_production_rejects_non_postgresql_or_unverified_tls(database_url: str) -> None:
    with pytest.raises(ValueError):
        Settings(environment="production", database_url=database_url)


def test_production_accepts_postgresql_with_verified_tls() -> None:
    settings = Settings(
        environment="production",
        database_url=("postgresql+psycopg://user:password@db.example/kcm?sslmode=verify-full"),
    )

    assert settings.database_url is not None


def test_production_migration_url_also_requires_verified_tls() -> None:
    verified_runtime_url = (
        "postgresql+psycopg://runtime:password@db.example/kcm?sslmode=verify-full"
    )
    unverified_migration_url = (
        "postgresql+psycopg://migrator:password@db.example/kcm?sslmode=require"
    )

    with pytest.raises(ValueError, match="KCM_MIGRATION_DATABASE_URL"):
        Settings(
            environment="production",
            database_url=verified_runtime_url,
            migration_database_url=unverified_migration_url,
        )


def test_settings_read_case_insensitive_prefixed_environment(monkeypatch) -> None:
    monkeypatch.setenv("kcm_app_name", "KCM Test")
    monkeypatch.setenv("KCM_ENVIRONMENT", "test")

    settings = Settings()

    assert settings.app_name == "KCM Test"
    assert settings.environment == "test"


def test_settings_ignore_unprefixed_environment(monkeypatch) -> None:
    monkeypatch.setenv("APP_NAME", "External")

    assert Settings().app_name == "KCM"


def test_settings_do_not_load_dotenv_file(monkeypatch, tmp_path) -> None:
    (tmp_path / ".env").write_text("KCM_APP_NAME=From file\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert Settings().app_name == "KCM"
