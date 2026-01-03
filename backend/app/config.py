from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://marketing_user:marketing_pass@localhost:5432/marketing_saas"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Claude API
    claude_api_key: str = ""
    claude_model: str = "claude-sonnet-4-20250514"

    # Application
    app_name: str = "Marketing SaaS Platform"
    debug: bool = True

    # File upload limits
    max_upload_size: int = 50 * 1024 * 1024  # 50MB

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
