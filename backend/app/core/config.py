"""Core configuration module for FoodERP backend using Pydantic Settings."""

from pathlib import Path
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Explicitly resolve path to backend/.env and backend/data directory
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE_PATH = BACKEND_DIR / ".env"
DATA_DIR = BACKEND_DIR / "data"
DEFAULT_DB_FILE = DATA_DIR / "fooderp.db"
DEFAULT_DATABASE_URL = f"sqlite:///{DEFAULT_DB_FILE.as_posix()}"


class Settings(BaseSettings):
    """Application settings and environment configuration."""

    APP_NAME: str = "FoodERP"
    APP_ENV: str = "development"
    DATABASE_URL: str = DEFAULT_DATABASE_URL
    SECRET_KEY: str = "fooderp-super-secret-key-nit-tiruchirappalli-enterprise-2026-prod-grade-key-32bytes"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_database_url(cls, v: Union[str, None]) -> str:
        """Default to local SQLite database file if empty."""
        if not v or not str(v).strip():
            return DEFAULT_DATABASE_URL
        return str(v).strip()

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Parse comma-separated strings or JSON arrays into a list of origins."""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]


# Singleton instance of settings
settings = Settings()
