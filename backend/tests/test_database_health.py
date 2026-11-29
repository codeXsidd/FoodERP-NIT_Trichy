from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from fastapi.testclient import TestClient

from app.api.routes import health
from app.db.session import create_sqlite_engine
from app.main import app


def test_db_health_endpoint_real_sqlite(tmp_path, monkeypatch):
    db_file = tmp_path / "health-test.db"
    engine = create_sqlite_engine(f"sqlite:///{db_file.as_posix()}")

    def real_temp_database_check():
        with engine.connect() as connection:
            value = connection.execute(text("SELECT 1")).scalar_one()
        return (value == 1, None if value == 1 else "unexpected result")

    monkeypatch.setattr(health, "check_database_connection", real_temp_database_check)
    with TestClient(app) as client:
        response = client.get("/api/v1/health/db")
    engine.dispose()

    assert db_file.exists()
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_select_1_execution(tmp_path):
    engine = create_sqlite_engine(f"sqlite:///{(tmp_path / 'select.db').as_posix()}")
    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1
    engine.dispose()


def test_db_health_endpoint_failure(monkeypatch):
    monkeypatch.setattr(
        health,
        "check_database_connection",
        lambda: (False, "private path or driver details must not leak"),
    )
    with TestClient(app) as client:
        response = client.get("/api/v1/health/db")
    assert response.status_code == 503
    body = response.json()
    assert body["detail"] == {"status": "error", "database": "disconnected"}
    assert "private path" not in response.text


def test_sqlite_foreign_keys_and_pragmas(tmp_path):
    engine = create_sqlite_engine(f"sqlite:///{(tmp_path / 'pragma.db').as_posix()}")
    with engine.begin() as connection:
        foreign_keys = connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one()
        busy_timeout = connection.exec_driver_sql("PRAGMA busy_timeout").scalar_one()
        connection.exec_driver_sql("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
        connection.exec_driver_sql(
            "CREATE TABLE child (id INTEGER PRIMARY KEY, parent_id INTEGER NOT NULL, "
            "FOREIGN KEY(parent_id) REFERENCES parent(id))"
        )
        try:
            connection.exec_driver_sql("INSERT INTO child (id, parent_id) VALUES (1, 999)")
        except IntegrityError:
            rejected_orphan = True
        else:
            rejected_orphan = False
    engine.dispose()
    assert foreign_keys == 1
    assert busy_timeout == 5000
    assert rejected_orphan is True
