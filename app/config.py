from functools import lru_cache
from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "YouTube Toolkit"
    secret_key: str = "change-me-in-production"
    gemini_api_key: str | None = None
    youtube_api_key: str | None = None
    supabase_url: str | None = None
    supabase_key: str | None = None
    monthly_free_script_limit: int = Field(
        default=3,
        validation_alias=AliasChoices("MONTHLY_FREE_SCRIPT_LIMIT", "DAILY_FREE_LIMIT"),
    )
    subscription_table: str = "profiles"
    subscription_user_id_column: str = "id"
    subscription_plan_column: str = "plan"
    free_plan_name: str = "free"
    pro_plan_name: str = "pro"
    usage_logs_table: str = "usage_logs"
    usage_logs_user_id_column: str = "user_id"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
