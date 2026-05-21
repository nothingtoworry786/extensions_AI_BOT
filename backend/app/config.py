"""Application configuration and settings.

All configuration is loaded from environment variables via pydantic-settings,
with sensible defaults for local development.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # ── App ──
    app_name: str = "Jarvis AI Research Assistant"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    workers: int = 1

    # ── CORS ──
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "chrome-extension://*",
        "moz-extension://*",
    ]

    # ── Database (PostgreSQL + pgvector) ──
    database_url: str = Field(
        default="postgresql+asyncpg://jarvis:jarvis@localhost:5432/jarvis",
        alias="DATABASE_URL",
    )
    database_url_sync: str = Field(
        default="postgresql+psycopg2://jarvis:jarvis@localhost:5432/jarvis",
        alias="DATABASE_URL_SYNC",
    )

    # ── Dev Mode ──
    dev_mode: bool = Field(default=True, alias="DEV_MODE")
    dev_user_id: str = Field(default="00000000-0000-0000-0000-000000000001", alias="DEV_USER_ID")

    # ── JWT ──
    jwt_secret_key: str = Field(
        default="change-me-in-production",
        alias="JWT_SECRET_KEY",
    )
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # ── LLM / AI ──
    groq_api_key: Optional[str] = Field(default=None, alias="GROQ_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    llm_model: str = "llama-3.1-8b-instant"

    # ── Embeddings / Vector Store (pgvector) ──
    embedding_model: str = "all-MiniLM-L6-v2"
    vector_embedding_dim: int = 384  # Dimension for all-MiniLM-L6-v2

    # ── Logging ──
    log_level: str = "INFO"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "allow",
    }


settings = Settings()
