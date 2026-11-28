"""Application configuration using Pydantic Settings."""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Onboarding Hub API"
    app_version: str = "1.0.0"
    debug: bool = False

    # CORS
    frontend_url: str = "https://onboarding-hub-frontend.vercel.app"
    allowed_origins: List[str] = ["http://localhost:5173"]

    # Data
    data_dir: str = "app/data"

    @property
    def cors_origins(self) -> List[str]:
        """Return list of allowed CORS origins including frontend URL."""
        origins = self.allowed_origins.copy()
        if self.frontend_url:
            # Strip trailing slashes to avoid CORS issues
            clean_url = self.frontend_url.rstrip('/')
            origins.append(clean_url)
        return origins


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()