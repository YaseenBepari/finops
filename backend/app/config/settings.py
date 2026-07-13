"""Application settings — environment-driven via Pydantic BaseSettings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration sourced from environment variables / .env file."""

    # Database
    DATABASE_URL: str = "sqlite:///./finops.db"

    # API
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = True

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Logging
    LOG_LEVEL: str = "INFO"

    # App metadata
    APP_NAME: str = "Cloud FinOps Intelligence Platform"
    APP_VERSION: str = "1.0.0"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()