from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_name: str = "leadgen-api"
    database_url: str = "postgresql+psycopg://leadgen:leadgen@localhost:5432/leadgen"
    auth_bypass: bool = True
    default_user_email: str = "owner@leadgen.internal"
    apollo_api_key: str | None = None
    job_runner_token: str | None = None
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
