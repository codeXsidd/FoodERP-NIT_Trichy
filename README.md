# FoodERP-NITTrichy — Phase 1

**Order-to-Audit System for a Small Food Manufacturer**  
Internship project foundation for the Centre for Digital Infrastructure, NIT Tiruchirappalli.

## Current delivery scope

This repository contains the Phase 1 foundation:
- React + TypeScript + Vite frontend
- FastAPI backend
- SQLAlchemy 2.x with local SQLite
- Backend and database health endpoints
- Pytest coverage for health and SQLite connectivity
- Setup and architecture documentation

This is **not yet the complete business ERP**. Sales, purchasing, BOM, production, stock ledger, GST billing, dispatch, payments, costing, and audit reports are subsequent phases and are not claimed as completed.

## Stack

- Frontend: React 18, TypeScript, Vite, Tailwind CSS, Axios, Lucide React
- Backend: Python 3.12+, FastAPI, SQLAlchemy 2.x, Pydantic Settings
- Database: local SQLite using Python's built-in sqlite3 driver
- Tests: Pytest and FastAPI TestClient

## Quick start (Windows PowerShell)

From the repository root:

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

From the repository root:

    python -m pytest backend\tests -v

From the frontend directory:

    npm run build

Health endpoints:
- GET /api/v1/health
- GET /api/v1/health/db — executes SELECT 1 against the local SQLite file.

## Database

The default database file is backend/data/fooderp.db. It is created when FastAPI starts and is ignored by Git. No Supabase account or hosted database is required.

See docs/ARCHITECTURE.md and docs/PHASE1_SETUP.md for implementation details.
