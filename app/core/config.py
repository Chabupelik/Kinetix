from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Kinetix"
    app_version: str = "1.0.0"
    show_docs: bool = True
    backend_port: int = 51235
    cors_origins: str = "*"

    @property
    def cors_origins_list(self) -> list[str]:
        origins = [
            item.strip() for item in self.cors_origins.split(",") if item.strip()
        ]
        return origins or ["*"]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
