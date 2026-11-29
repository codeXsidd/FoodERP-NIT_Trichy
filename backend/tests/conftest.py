"""Shared Pytest fixtures for FoodERP integration tests."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User, UserRole


@pytest.fixture()
def db_session():
    """Create an isolated in-memory SQLite database with foreign keys enabled for each test."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragmas(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.execute("PRAGMA busy_timeout=5000;")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()

    # Seed the five operational roles plus the read-only Owner role
    users = [
        User(username="admin", email="admin@test.local", full_name="Admin User", hashed_password=hash_password("admin123"), role=UserRole.ADMIN, is_active=True),
        User(username="salesman", email="sales@test.local", full_name="Sales User", hashed_password=hash_password("sales123"), role=UserRole.SALESMAN, is_active=True),
        User(username="storekeeper", email="store@test.local", full_name="Store User", hashed_password=hash_password("store123"), role=UserRole.STOREKEEPER, is_active=True),
        User(username="production", email="prod@test.local", full_name="Prod User", hashed_password=hash_password("prod123"), role=UserRole.PRODUCTION_MANAGER, is_active=True),
        User(username="accountant", email="acc@test.local", full_name="Acc User", hashed_password=hash_password("acc123"), role=UserRole.ACCOUNTANT, is_active=True),
        User(username="owner", email="owner@test.local", full_name="Owner User", hashed_password=hash_password("owner123"), role=UserRole.OWNER, is_active=True),
    ]
    session.add_all(users)
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    """FastAPI TestClient wired to the isolated test DB session."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers():
    """Factory fixture returning Authorization Bearer headers for any role."""
    def _headers(username: str, role: str):
        token = create_access_token(data={"sub": username, "role": role})
        return {"Authorization": f"Bearer {token}"}
    return _headers
