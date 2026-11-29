# Phase 1 Setup Guide – Windows PowerShell (Local SQLite)

This document provides exact, reproducible commands to set up, run, and verify **FoodERP-NITTrichy (Phase 1)** on Windows 10/11 using PowerShell with a local SQLite database.

---

## 1. Prerequisites

Ensure you have the following installed on your Windows machine:
- **Python**: 3.10, 3.11, or 3.12
- **Node.js**: v18.0.0 or higher (v20+ recommended)
- **Git**: Installed and configured

To verify prerequisites in PowerShell:
```powershell
python --version
node --version
npm --version
git --version
```

---

## 2. Standardized Project Directory & Root Virtual Environment

FoodERP-NITTrichy standardizes the Python virtual environment at the **project root**:
```
FoodERP-NITTrichy/
├── .venv/               <-- Standardized Root Virtual Environment
├── backend/
│   ├── .env             <-- Local overrides (optional, never committed)
│   ├── .env.example     <-- Template configuration
│   ├── requirements.txt <-- Pinned backend dependencies
│   ├── data/            <-- Local database directory
│   │   ├── .gitkeep     <-- Preserves folder in git
│   │   └── fooderp.db   <-- SQLite database file (auto-created on startup)
│   └── app/
└── frontend/
```

### 2.1 Create & Activate the Root Virtual Environment
Open PowerShell at the project root:
```powershell
cd c:\Users\siddh\Music\FoodERP-NITTrichy

# Create root virtual environment (if not already present)
python -m venv .venv

# Note: If PowerShell displays an ExecutionPolicy error, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Activate virtual environment
.\.venv\Scripts\Activate.ps1
```

### 2.2 Install Backend Dependencies
With the root `.venv` active:
```powershell
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

---

## 3. Local SQLite Database Configuration

### 3.1 Zero-Configuration Setup
FoodERP uses local SQLite stored at:
```
backend/data/fooderp.db
```
- **No external accounts or cloud subscriptions** are required.
- The `backend/data/` directory is **automatically created** on application startup.
- Foreign key constraints are enforced automatically via `PRAGMA foreign_keys = ON`.
- Lock timeout is set to 5000ms via `PRAGMA busy_timeout = 5000`.

### 3.2 Optional Environment Configuration
If you wish to configure application parameters, copy `backend/.env.example` to `backend/.env`:
```powershell
Copy-Item backend\.env.example backend\.env
```
Contents of `backend/.env`:
```ini
APP_NAME=FoodERP
APP_ENV=development
# Optional: Override default SQLite database path
# DATABASE_URL=sqlite:///path/to/custom.db
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

---

## 4. Starting the Application Services

### 4.1 Start the FastAPI Backend
In your activated root PowerShell terminal:
```powershell
cd c:\Users\siddh\Music\FoodERP-NITTrichy
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --app-dir backend --host 127.0.0.1 --port 8000
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive OpenAPI / Swagger Docs: `http://127.0.0.1:8000/docs`
- Backend Health Check: `http://127.0.0.1:8000/api/v1/health`
- SQLite Database Health Check: `http://127.0.0.1:8000/api/v1/health/db`

### 4.2 Start the React Frontend
In a **second PowerShell window**:
```powershell
cd c:\Users\siddh\Music\FoodERP-NITTrichy\frontend
npm install
npm run dev
```
- Web Application: `http://localhost:5173`
- Vite automatically reverse-proxies `/api` requests to `http://127.0.0.1:8000`.

---

## 5. Verification & Testing

### 5.1 Run Automated Pytest Suite
Automated tests execute against real temporary SQLite databases and verify health endpoints, `SELECT 1` queries, and `PRAGMA` enforcement:
```powershell
cd c:\Users\siddh\Music\FoodERP-NITTrichy
.\.venv\Scripts\Activate.ps1
python -m pytest backend/tests -v
```
Expected output:
```text
backend\tests\test_database_health.py::test_db_health_endpoint_real_sqlite PASSED
backend\tests\test_database_health.py::test_select_1_execution PASSED
backend\tests\test_database_health.py::test_db_health_endpoint_failure PASSED
backend\tests\test_database_health.py::test_sqlite_foreign_keys_and_pragmas PASSED
backend\tests\test_health.py::test_health_endpoint_status_code PASSED
backend\tests\test_health.py::test_health_endpoint_json_body PASSED
==== 6 passed in 0.X s ====
```

### 5.2 Live Database Health Endpoint Verification
With the backend running:
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health/db"
```
Expected output:
```json
{
  "status": "ok",
  "database": "connected"
}
```

### 5.3 Frontend TypeScript Verification & Build
In the `frontend` directory:
```powershell
cd c:\Users\siddh\Music\FoodERP-NITTrichy\frontend
npm run build
```
Validates strict TypeScript typings (`tsc`) and compiles production assets into `frontend/dist/`.

---

## 6. Database Backup & Management

To back up the local SQLite database file:
```powershell
# Copy the database file to a timestamped backup
Copy-Item backend\data\fooderp.db "backend\data\fooderp_backup_$(Get-Date -Format yyyyMMdd_HHmmss).db"
```
Or using the SQLite command-line tool (if installed):
```powershell
sqlite3 backend\data\fooderp.db ".backup 'backend\data\fooderp_backup.db'"
```
