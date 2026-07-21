"""
CodeLens - Application Configuration
Pydantic Settings v2 for type-safe, env-driven configuration.
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Literal

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Priority: env vars > .env file > default values.
    All secrets must be provided via environment in production.
    """

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Allow extra env vars without crashing
    )

    # ------------------------------------------------------------------
    # Environment
    # ------------------------------------------------------------------
    environment: Literal["development", "staging", "production"] = Field(
        default="development",
        description="Deployment environment",
    )
    debug: bool = Field(default=False, description="Enable debug mode")

    @field_validator("debug", mode="before")
    @classmethod
    def _infer_debug(cls, v: bool, info) -> bool:
        """Auto-enable debug in development unless explicitly set."""
        if v is not None:
            return v
        return info.data.get("environment") == "development"

    # ------------------------------------------------------------------
    # Server
    # ------------------------------------------------------------------
    app_name: str = Field(default="CodeLens", description="Application display name")
    app_version: str = Field(default="0.1.0", description="API version")
    api_v1_prefix: str = Field(default="/api/v1", description="API route prefix")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000"],
        description="Allowed CORS origins (comma-separated in env)",
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, v):
        """Parse comma-separated CORS origins from env string."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # ------------------------------------------------------------------
    # Database
    # ------------------------------------------------------------------
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/codelens",
        description="Full async PostgreSQL connection string",
    )
    db_echo: bool = Field(
        default=False,
        description="Log all SQL statements",
    )

    @field_validator("db_echo", mode="before")
    @classmethod
    def _infer_db_echo(cls, v: bool, info) -> bool:
        """Auto-enable SQL echo in development."""
        if v is not None:
            return v
        return info.data.get("environment") == "development"

    # ------------------------------------------------------------------
    # Redis
    # ------------------------------------------------------------------
    redis_url: RedisDsn = Field(
        default="redis://localhost:6379/0",
        description="Redis connection string for caching and ARQ",
    )

    # ------------------------------------------------------------------
    # Authentication (JWT)
    # ------------------------------------------------------------------
    jwt_secret: str = Field(
        default="dev-secret-change-me-in-production",
        description="HS256 signing secret. MUST be strong in production.",
    )
    jwt_algorithm: str = Field(default="HS256", description="JWT signing algorithm")
    jwt_access_token_expire_minutes: int = Field(
        default=60 * 24 * 7,  # 7 days for MVP
        description="Access token expiry in minutes",
    )

    # ------------------------------------------------------------------
    # AI / LLM
    # ------------------------------------------------------------------
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key. Required for AI features.",
    )
    openai_model: str = Field(
        default="gpt-4o-mini",
        description="Default LLM model for generation tasks",
    )
    openai_max_tokens: int = Field(default=4096, description="Max tokens per completion")
    openai_temperature: float = Field(default=0.3, description="Sampling temperature")

    # ------------------------------------------------------------------
    # Repository Upload
    # ------------------------------------------------------------------
    max_repo_size_mb: int = Field(
        default=50,
        description="Maximum uploaded repository size in megabytes",
    )
    upload_dir: str = Field(
        default="/tmp/codelens/uploads",
        description="Temporary directory for uploaded repositories",
    )

    # ------------------------------------------------------------------
    # Sandbox (Lightweight MVP)
    # ------------------------------------------------------------------
    sandbox_timeout_seconds: int = Field(
        default=10,
        description="Maximum execution time for student code",
    )
    sandbox_max_output_bytes: int = Field(
        default=64 * 1024,  # 64 KB
        description="Maximum stdout/stderr capture per execution",
    )
    sandbox_max_memory_mb: int = Field(
        default=128,
        description="Maximum memory allowed per sandbox execution",
    )

    # ------------------------------------------------------------------
    # Derived helpers
    # ------------------------------------------------------------------
    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        return self.environment == "development"

    @property
    def max_repo_size_bytes(self) -> int:
        return self.max_repo_size_mb * 1024 * 1024


# ---------------------------------------------------------------------------
# Singleton accessor
# ---------------------------------------------------------------------------
@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance.

    LRU cache ensures we only parse env vars once per process lifetime.
    """
    return Settings()


# Convenience export for modules that import directly
settings = get_settings()
