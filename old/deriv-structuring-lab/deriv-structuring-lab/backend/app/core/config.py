from __future__ import annotations

from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # If DATABASE_URL isn't set, we fall back to a local SQLite file for dev.
    DATABASE_URL: str = "sqlite:///./dev.db"

    # Comma-separated list. For local dev: http://localhost:3000
    CORS_ORIGINS: str = "http://localhost:3000"

    ENV: str = "dev"  # dev | prod

    # Treasury XML feed base (used by macro scenario explorer)
    TREASURY_XML_URL: str = (
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
    )

    APP_NAME: str = "Deriv Structuring Lab API"

    # Safety to avoid returning too many rows to the UI by default
    RUNS_MAX_RETURN: int = 50

    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
