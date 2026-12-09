from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Job Hunter"
    database_url: str = "sqlite:///./job_hunter.db"
    search_interval_minutes: int = 30

    enable_scheduler: bool = False
    auto_apply_enabled: bool = False
    min_match_score: int = 75

    openai_api_key: str | None = None
    groq_api_key: str | None = None

    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()