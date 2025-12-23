from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration.

    Keep this small in step1.
    Extend in later steps (database URL, auth secrets, etc.).
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Option Pricer"
    ENV: str = "dev"  # dev | prod

    # Comma-separated list of allowed origins.
    # For step1 (single FastAPI origin), you can keep this as "*".
    CORS_ORIGINS: str = "*"

    def cors_origins_list(self) -> List[str]:
        raw = self.CORS_ORIGINS.strip()
        if raw == "*":
            return ["*"]
        return [o.strip() for o in raw.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
