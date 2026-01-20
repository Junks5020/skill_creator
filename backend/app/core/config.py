from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration settings."""

    app_name: str = "Skills Creator API"
    version: str = "0.1.0"
    debug: bool = False

    api_v1_prefix: str = "/api/v1"
    siliconflow_api_key: str | None = None

    # Database settings
    database_url: str = "postgresql+asyncpg://skills_creator:skills_creator_dev@localhost:5433/skills_creator"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
