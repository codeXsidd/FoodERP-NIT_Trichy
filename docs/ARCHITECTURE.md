# FoodERP Architecture — Phase 1

## Runtime shape

Browser (React + TypeScript) → Vite development proxy on port 5173 → FastAPI on port 8000 → SQLAlchemy 2.x → Python sqlite3 driver → backend/data/fooderp.db.

The browser never opens the database file. All database access belongs to the backend.

## Backend layers

- backend/app/main.py constructs FastAPI, configures CORS, and initializes the local database file on application startup.
- backend/app/core/config.py resolves the backend directory, data directory, default SQLite URL, and optional environment settings.
- backend/app/db/session.py creates the SQLAlchemy engine, enables SQLite foreign-key enforcement and busy timeout, and performs the real SELECT 1 health check.
- backend/app/api/routes/health.py exposes API and database health endpoints.

## SQLite decisions

- SQLite is embedded, file-based and requires no database server or hosted account.
- The database path is derived from the source file location, not the current terminal directory.
- check_same_thread=False permits connections to be used from FastAPI worker threads. SQLAlchemy manages connection acquisition.
- PRAGMA foreign_keys=ON activates foreign-key enforcement on every connection.
- PRAGMA busy_timeout=5000 allows a connection to wait up to five seconds when another transaction holds a lock.
- Phase 1 does not create business tables. Later schema changes should use explicit Alembic migrations.

## API flow

1. The frontend calls /api/v1/health and /api/v1/health/db through the Vite proxy.
2. FastAPI handles each request.
3. The database health route calls check_database_connection().
4. SQLAlchemy opens a SQLite connection and executes SELECT 1.
5. The API reports connected only when the query succeeds; otherwise it returns HTTP 503 with a sanitized response.

## Production considerations

SQLite is appropriate for local development and single-machine prototypes. For deployment with multiple concurrent users on separate devices, evaluate a server database and persistent storage before production. The application must not expose the SQLite file over the network or put it in a public web directory.
