"""Application settings.

Values are read from environment variables or from a ``.env`` file in the
``backend`` folder. See ``.env.example`` for every available key.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # "Development" enables the interactive API docs at /docs.
    app_env: str = "Development"
    log_level: str = "INFO"

    # Any SQLAlchemy URL works: SQLite (default), PostgreSQL, SQL Server, MySQL...
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'docs_appointment.db').as_posix()}"

    jwt_key: str = "DevelopmentOnlySecretKey_ChangeMe_AtLeast32CharactersLong!"
    jwt_issuer: str = "DocsAppointmentAPI"
    jwt_audience: str = "DocsAppointmentApp"
    jwt_expire_minutes: int = 1440

    # JSON list in the environment, e.g. CORS_ORIGINS=["http://localhost:4200"]
    cors_origins: list[str] = ["http://localhost:4200"]

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if not settings.jwt_key:
        raise RuntimeError("JWT key is not configured")
    if not settings.jwt_issuer:
        raise RuntimeError("JWT issuer is not configured")
    if not settings.jwt_audience:
        raise RuntimeError("JWT audience is not configured")
    return settings
