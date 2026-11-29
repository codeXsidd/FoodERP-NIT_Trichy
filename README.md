# FoodERP-NITTrichy — Phase 1

**Order-to-Audit System for a Small Food Manufacturer**  
Internship project foundation for the Centre for Digital Infrastructure, NIT Tiruchirappalli.

## Download the project

Download **FoodERP-NIT_Trichy_Phase1.zip** from this repository and extract it. The archive contains the complete Phase 1 source tree.

## Current delivery scope

This is the **Phase 1 foundation**, not the complete business ERP. It includes:
- React + TypeScript + Vite frontend
- FastAPI backend
- SQLAlchemy 2.x with local SQLite
- Live backend and SQLite health endpoints
- Pytest coverage for the health and SQLite connection layer
- Windows PowerShell setup and architecture documentation

Sales, purchasing, BOM, production, stock ledger, GST billing, dispatch, payments, costing, and audit reports are planned for later phases and are not claimed as completed.

## Stack

- Frontend: React 18, TypeScript, Vite, Tailwind CSS, Axios, Lucide React
- Backend: Python 3.12+, FastAPI, SQLAlchemy 2.x, Pydantic Settings
- Database: local SQLite via Python's built-in sqlite3 driver
- Tests: Pytest and FastAPI TestClient

## Quick start (Windows PowerShell)

From the extracted project root, create and activate a virtual environment, install backend dependencies, and start FastAPI:

    py -3.12 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r backend\requirements.txt
    python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000

In a second terminal:

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173.

## Verification

From the project root:

    python -m pytest backend\tests -v

Then, inside frontend:

    npm run build

The backend health routes are:
- GET /api/v1/health
- GET /api/v1/health/db — performs an actual SELECT 1 against the local SQLite file.

## Database

The default database file is backend/data/fooderp.db, created when FastAPI starts. It is ignored by Git. No Supabase account or hosted database is required.

See docs/ARCHITECTURE.md and docs/PHASE1_SETUP.md in the archive for details.
