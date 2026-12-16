"""Typed application configuration loaded from environment variables.

Secrets are intentionally supplied at runtime. The repository only contains placeholder values
in the root environment template.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the API and its infrastructure adapters."""

    app_name: str = "Enterprise AI Knowledge Agent"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://knowledge_agent:change-me-locally@localhost:5432/knowledge_agent"
    cors_origins: str = "http://localhost:5173"
    max_upload_bytes: int = 10 * 1024 * 1024
    embedding_provider: Literal["development", "sentence-transformers"] = "development"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def allowed_origins(self) -> list[str]:
        """Return configured comma-separated CORS origins as a normalized list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings for the current process."""
    return Settings()
