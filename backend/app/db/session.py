"""Database engine, session management, and connectivity verification."""

import logging
from typing import Generator, Optional, Tuple
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings, DATA_DIR

logger = logging.getLogger(__name__)

# Cached SQLAlchemy engine instance
_engine: Optional[Engine] = None
_session_factory: Optional[sessionmaker] = None


def init_db_directory() -> None:
    """Ensure the backend/data directory exists for the SQLite database."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        logger.error("Failed to create database directory: %s", exc.__class__.__name__)


def create_sqlite_engine(db_url: str) -> Engine:
    """Create a configured SQLAlchemy engine for SQLite."""
    connect_args = {}
    if db_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    engine = create_engine(
        db_url,
        connect_args=connect_args,
    )

    # Configure SQLite PRAGMAs on every connection
    if db_url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def set_sqlite_pragmas(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON;")
            cursor.execute("PRAGMA busy_timeout=5000;")
            cursor.close()

    return engine


def get_engine() -> Engine:
    """Create or return the cached SQLAlchemy 2.x engine for local SQLite."""
    global _engine
    if _engine is not None:
        return _engine

    init_db_directory()
    db_url = settings.DATABASE_URL.strip() if settings.DATABASE_URL else ""
    if not db_url:
        from app.core.config import DEFAULT_DATABASE_URL
        db_url = DEFAULT_DATABASE_URL

    _engine = create_sqlite_engine(db_url)
    logger.info("SQLAlchemy SQLite engine initialized successfully.")
    return _engine


def get_session_factory() -> sessionmaker:
    """Return the thread-safe sessionmaker bound to the active engine."""
    global _session_factory
    if _session_factory is not None:
        return _session_factory

    engine = get_engine()
    _session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _session_factory


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency for database session management."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def check_database_connection() -> Tuple[bool, Optional[str]]:
    """Test actual connectivity to the SQLite database by running 'SELECT 1'.
    
    Returns:
        (True, None) on successful query execution.
        (False, error_message) on connection failure.
        Ensures no internal paths or sensitive details are exposed.
    """
    try:
        engine = get_engine()
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            scalar = result.scalar()
            if scalar == 1:
                return True, None
            return False, "Database test query returned unexpected result."
    except Exception as exc:
        logger.error("Database health check failed: %s", exc.__class__.__name__)
        return False, "Database service is unavailable."
