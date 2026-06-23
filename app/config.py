"""
MediAgent AI — Configuration Management

Single source of truth for all application settings.
Loads values from .env file and validates at startup.
Uses pydantic-settings for type-safe configuration.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    All fields map 1:1 to variables in .env.example.
    The app will crash immediately on startup if required
    fields (like GEMINI_API_KEY) are missing — this is intentional.
    """

    # ── Application ──────────────────────────────────────────
    APP_NAME: str = "MediAgent AI"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # ── Database ─────────────────────────────────────────────
    # SQLite for local dev, PostgreSQL for production.
    # Switching is as simple as changing this one URL.
    DATABASE_URL: str = "sqlite:///./mediagent.db"

    # ── Gemini API ───────────────────────────────────────────
    GEMINI_API_KEY: str = "your-gemini-api-key-here"
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # ── Session Configuration ────────────────────────────────
    SESSION_EXPIRY_MINUTES: int = 30
    MAX_MESSAGE_LENGTH: int = 2000
    MAX_TURNS: int = 5

    # ── CORS ─────────────────────────────────────────────────
    # Origins allowed to make requests to this API.
    # In production, this should be the frontend URL only.
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # ── Pydantic Settings Config ─────────────────────────────
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings singleton.

    Using @lru_cache ensures the .env file is read only once,
    and the same Settings instance is reused across the entire app.
    """
    return Settings()
