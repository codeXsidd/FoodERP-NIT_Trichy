"""SQLAlchemy engine and local SQLite connection checks."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Optional

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine

from app.core.config import DATA_DIR, DEFAULT_DATABASE_URL, settings

logger = logging.getLogger(__name__)


def init_db_directory() -> None:
    """Ensure the local directory for the SQLite file exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def create_sqlite_engine(database_url: str) -> Engine:
    """Create a SQLAlchemy engine and enable SQLite integrity pragmas."""
    if not database_url.startswith("sqlite:"):
        raise ValueError("Only SQLite database URLs are supported in this build.")

    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False, "timeout": 5.0},
        pool_pre_ping=True,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=5000")
        finally:
            cursor.close()

    return engine


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the process-wide SQLite engine."""
    init_db_directory()
    configured_url = (settings.database_url or "").strip()
    database_url = configured_url or DEFAULT_DATABASE_URL
    return create_sqlite_engine(database_url)


def check_database_connection() -> tuple[bool, Optional[str]]:
    """Run a real SELECT 1 against the configured local SQLite database."""
    try:
        with get_engine().connect() as connection:
            result = connection.execute(text("SELECT 1")).scalar_one()
        if result == 1:
            return True, None
        return False, "Database health query returned an unexpected result."
    except Exception as exc:  # deliberately avoid exposing exception details
        logger.error("SQLite health check failed (%s)", type(exc).__name__)
        return False, "Local database is unavailable."


def initialize_database_storage() -> None:
    """Create/open the SQLite file without creating business tables."""
    init_db_directory()
    with get_engine().connect() as connection:
        connection.execute(text("SELECT 1"))
