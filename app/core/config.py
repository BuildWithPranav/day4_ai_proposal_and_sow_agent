from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="proposal-sow-agent", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    database_url: str = Field(default="sqlite+aiosqlite:///./proposal_agent.db", alias="DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    internal_api_key: str = Field(default="dev-internal-key", alias="INTERNAL_API_KEY")
    public_base_url: str = Field(default="http://localhost:8000", alias="PUBLIC_BASE_URL")
    default_rate_limit: str = Field(default="60/minute", alias="DEFAULT_RATE_LIMIT")
    approval_link_ttl_hours: int = Field(default=72, alias="APPROVAL_LINK_TTL_HOURS")
    celery_task_always_eager: bool = Field(default=False, alias="CELERY_TASK_ALWAYS_EAGER")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")
    openai_base_url: str | None = Field(default=None, alias="OPENAI_BASE_URL")

    slack_webhook_url: str | None = Field(default=None, alias="SLACK_WEBHOOK_URL")
    sendgrid_api_key: str | None = Field(default=None, alias="SENDGRID_API_KEY")
    default_from_email: str = Field(default="ops@example.com", alias="DEFAULT_FROM_EMAIL")
    auto_send_on_approval: bool = Field(default=False, alias="AUTO_SEND_ON_APPROVAL")


@lru_cache
def get_settings() -> Settings:
    return Settings()
