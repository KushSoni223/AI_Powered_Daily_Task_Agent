
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "AI Daily Task Agent"
    APP_VERSION: str = "1.0.0"

    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    DATABASE_URL: str | None = None

    GEMINI_API_KEY: str | None = None

    SECRET_KEY: str | None = None
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    model_config = SettingsConfigDict(
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
