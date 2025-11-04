"""
Backend configuration using Pydantic settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # API Settings
    api_title: str = "NovelForge API"
    api_version: str = "0.1.0"
    api_prefix: str = "/api/v1"
    debug: bool = False

    # Database
    database_url: str = "postgresql+asyncpg://novelforge:novelforge@localhost:5432/novelforge"

    # Redis (for Dramatiq and caching)
    redis_url: str = "redis://localhost:6379/0"

    # Authentication
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 1 week

    # Anthropic API
    anthropic_api_key: Optional[str] = None

    # Storage
    artifacts_dir: str = "./artifacts"

    # CORS
    allowed_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
    ]


# Global settings instance
settings = Settings()
