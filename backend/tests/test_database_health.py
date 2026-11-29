"""Tests for SQLite database health check endpoint, query execution, and PRAGMAs."""

import pytest
import sqlite3
from httpx import ASGITransport, AsyncClient
from unittest.mock import patch
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.main import app
from app.db.session import check_database_connection, create_sqlite_engine
import app.db.session as session_module


@pytest.mark.asyncio
async def test_db_health_endpoint_real_sqlite(tmp_path):
    """TEST: Database health endpoint returns HTTP 200 with a real SQLite database."""
    test_db = tmp_path / "test_fooderp.db"
    test_engine = create_sqlite_engine(f"sqlite:///{test_db.as_posix()}")

    with patch.object(session_module, "get_engine", return_value=test_engine):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
            response = await ac.get("/api/v1/health/db")

        assert response.status_code == 200
        assert response.json() == {
            "status": "ok",
            "database": "connected",
        }


@pytest.mark.asyncio
async def test_select_1_execution(tmp_path):
    """TEST: Successful SELECT 1 execution returns (True, None)."""
    test_db = tmp_path / "test_select1.db"
    test_engine = create_sqlite_engine(f"sqlite:///{test_db.as_posix()}")

    with patch.object(session_module, "get_engine", return_value=test_engine):
        is_connected, error = check_database_connection()
        assert is_connected is True
        assert error is None


@pytest.mark.asyncio
async def test_db_health_endpoint_failure():
    """TEST: Database health endpoint returns HTTP 503 when connectivity fails."""
    with patch(
        "app.api.routes.health.check_database_connection",
        return_value=(False, "Database service is unavailable."),
    ):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
            response = await ac.get("/api/v1/health/db")

        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "error"
        assert data["database"] == "disconnected"
        assert data["message"] == "Database service is unavailable."
        # Verify internal paths or sensitive details are never leaked
        assert "fooderp.db" not in response.text
        assert "sqlite:///" not in response.text


def test_sqlite_foreign_keys_and_pragmas(tmp_path):
    """TEST: Verify PRAGMA foreign_keys=ON and PRAGMA busy_timeout=5000 enforcement."""
    test_db = tmp_path / "test_pragmas.db"
    engine = create_sqlite_engine(f"sqlite:///{test_db.as_posix()}")

    with engine.connect() as conn:
        # 1. Verify PRAGMA values directly
        fk_status = conn.execute(text("PRAGMA foreign_keys")).scalar()
        assert fk_status == 1, "PRAGMA foreign_keys should be 1 (ON)"

        busy_timeout = conn.execute(text("PRAGMA busy_timeout")).scalar()
        assert busy_timeout == 5000, "PRAGMA busy_timeout should be 5000ms"

        # 2. Verify foreign key constraint enforcement
        conn.execute(text("CREATE TABLE parent (id INTEGER PRIMARY KEY);"))
        conn.execute(
            text(
                "CREATE TABLE child ("
                "  id INTEGER PRIMARY KEY, "
                "  parent_id INTEGER REFERENCES parent(id)"
                ");"
            )
        )
        conn.execute(text("INSERT INTO parent (id) VALUES (1);"))
        conn.execute(text("INSERT INTO child (id, parent_id) VALUES (10, 1);"))
        conn.commit()

        # Attempt to insert orphan child - must fail with IntegrityError
        with pytest.raises(IntegrityError):
            conn.execute(text("INSERT INTO child (id, parent_id) VALUES (20, 999);"))
            conn.commit()
