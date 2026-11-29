# Phase 1 setup — Windows PowerShell

## Requirements

- Python 3.12+
- Node.js 22 LTS
- npm and Git

## Backend setup

Run from the repository root:

    py -3.12 -m venv .venv
    .\\.venv\\Scripts\\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r backend\\requirements.txt

Optional configuration:

    Copy-Item backend\\.env.example backend\\.env

The default path is backend/data/fooderp.db. The backend creates the directory and database file when it starts. Do not add this file to Git.

Start the backend:

    python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000

## Frontend setup

In a second terminal:

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173.

## Verification

From the repository root, with .venv active:

    python -m pytest backend\\tests -v

From the frontend directory:

    npm run build

Health endpoints:
- http://127.0.0.1:8000/api/v1/health
- http://127.0.0.1:8000/api/v1/health/db

## Git safety

    git status
    git check-ignore -v backend\\data\\fooderp.db

backend/.env, .venv, node_modules, frontend build output and SQLite database files must be ignored.

## Backup

For a simple offline backup, stop the backend and copy backend/data/fooderp.db to a secure backup location. For a live backup, use SQLite's online backup API rather than copying a database file during active writes.
