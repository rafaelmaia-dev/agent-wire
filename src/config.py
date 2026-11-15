from datetime import datetime, time

from typing import Literal

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file_encoding="UTF-8", env_file=".env")
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHAT_ID: int
    GROQ_API_KEY: str
    DATABASE_URL: str
    DELIVERY_MODE: Literal["digest", "realtime"] = "digest"
    DIGEST_SCHEDULE: list[time]
    DIGEST_MAX_ARTICLES: int
    APP_ENV: Literal["dev", "test", "qa", "prod"]

    @field_validator("DIGEST_SCHEDULE", mode="before")
    @classmethod
    def parse_schedule(cls, v):
        if isinstance(v, str):
            return [time.fromisoformat(t.strip()) for t in v.split(",")]
        return v

    @model_validator(mode='after')
    def validates_db_matches_env(self) -> 'Settings':
        if not self.DATABASE_URL.endswith("/agentwire" if self.APP_ENV == "prod" else f"/agentwire_{self.APP_ENV}"):
            raise ValueError(f"APP_ENV must end with dev, test, qa or prod, got {self.APP_ENV} and DATABASE_URL must end with /agentwire")
        return self
    

settings = Settings()


