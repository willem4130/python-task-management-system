"""Application configuration management."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application
    app_name: str = "Python02"
    app_version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"

    # API settings (for FastAPI projects)
    api_host: str = (
        "127.0.0.1"  # Use 127.0.0.1 for security; set to 0.0.0.0 in production via env
    )
    api_port: int = 8000
    api_workers: int = 1
    allowed_origins: list[str] = ["http://localhost:3000"]

    # AI settings (for AI projects)
    ai_provider: str = "openai"  # Can be overridden by AI_PROVIDER env var
    ai_model: str = "gpt-5-mini"  # Can be overridden by AI_MODEL env var (e.g., gpt-5-mini, gpt-4, gpt-4-turbo, gpt-3.5-turbo)
    ai_max_tokens: Optional[int] = None  # Can be overridden by AI_MAX_TOKENS env var
    ai_temperature: float = 0.7  # Can be overridden by AI_TEMPERATURE env var
    openai_api_key: Optional[str] = None  # Set via OPENAI_API_KEY env var
    anthropic_api_key: Optional[str] = None  # Set via ANTHROPIC_API_KEY env var

    # CLI settings (for CLI projects)
    config_file: str = "~/.Python02/config.yaml"
    data_dir: str = "~/.Python02/data"

    # Database settings
    database_url: str = "sqlite+aiosqlite:///./database.db"

    # Security settings
    secret_key: str = "dev-secret-key-CHANGE-IN-PRODUCTION"  # Override with secure random key in production
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


# Global settings instance
settings = Settings()
