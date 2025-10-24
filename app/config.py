from __future__ import annotations

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, case_sensitive=False)

    # App
    APP_NAME: str = "LeadBot"
    ENV: str = "development"
    TESTING: bool = False
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./leadbot.db"

    # Broker / Celery
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672//"
    WHATSAPP_RATE_LIMIT: str = "100/h"  # Celery-style rate limit
    BATCH_SIZE: int = 100

    # External services
    LINKEDIN_EMAIL: str | None = None
    LINKEDIN_PASSWORD: str | None = None

    CLEARBIT_API_KEY: str | None = None

    LLM_PROVIDER: str = "openai"
    OPENAI_API_KEY: str | None = None

    TWILIO_ACCOUNT_SID: str | None = None
    TWILIO_AUTH_TOKEN: str | None = None
    TWILIO_WHATSAPP_FROM: str | None = None

    # Security
    SECRET_KEY: str = "change-me"
    HASH_SALT: str = "leadbot_salt"

    # Server
    SERVER_BASE_URL: str = "http://localhost:8000"

    @property
    def mock_mode(self) -> bool:
        has_twilio = bool(self.TWILIO_ACCOUNT_SID and self.TWILIO_AUTH_TOKEN and self.TWILIO_WHATSAPP_FROM)
        return self.TESTING or not has_twilio


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
