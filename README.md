# FoodERP-NITTrichy

**Order-to-Audit Management System for a Small-Scale South Indian Packaged Food Manufacturer**  
Developed for the Centre for Digital Infrastructure, NIT Tiruchirappalli.

---

## Architecture & Technology Stack

FoodERP uses a **modular monolithic architecture** with strict separation between the React frontend, FastAPI business logic, and local SQLite persistence:

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, React Router v6, Axios, React Hook Form + Zod, Recharts
- **Backend:** Python, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PyJWT, bcrypt
- **Database:** Local SQLite (`backend/data/fooderp.db`) with `PRAGMA foreign_keys=ON` and `PRAGMA busy_timeout=5000`
- **Testing:** Pytest + HTTPX (backend integration suite plus the NIT Trichy Murukku 200 g acceptance scenario)

---

## Core Business Workflows

### 1. Sales-to-Audit Workflow
1. **Salesman Order** (`DRAFT` -> `PENDING_APPROVAL`)
2. **Admin Approval** (`APPROVED`)
3. **GST Tax Invoice** (`Decimal`-accurate CGST+SGST for Tamil Nadu intra-state; IGST for inter-state)
4. **Dispatch** (atomic finished goods stock reduction in `InventoryLedger`)
5. **Payment Collection** (allocated to invoices, updating customer outstanding balance)
6. **Reports & Audit Trail** (CSV exports, GST reconciliation, append-only `AuditLog`)

### 2. Production-to-Audit Workflow
1. **Raw Material Purchase Order** -> **Admin Approval** -> **Goods Receipt Note (GRN)** (stock IN)
2. **Versioned Bill of Materials (BOM)** (raw materials + packaging + standard wastage %)
3. **Production Order** (`PLANNED` -> `IN_PROGRESS` -> `COMPLETED`)
4. **Completion & Variance Costing** (deducts raw materials & packaging, adds finished goods, records `ProductionCosting` variance vs BOM standard cost)

---

## Quick Start (Windows PowerShell)

All commands assume you are in the project root (`FoodERP-NITTrichy`).

### 1. Backend Setup & Database Migration
```powershell
# Activate root virtual environment
.\.venv\Scripts\Activate.ps1

# Copy environment template if not already created
Copy-Item backend\.env.example backend\.env -ErrorAction SilentlyContinue

# Apply Alembic migrations
cd backend
..\.venv\Scripts\python.exe -m alembic upgrade head
cd ..

# Seed initial demo data (idempotent)
.\.venv\Scripts\python.exe backend\scripts\seed.py

# Start FastAPI backend server
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests to `http://127.0.0.1:8000`.

---

## Demo Accounts (Seeded)

| Role | Username | Password | Access Scope |
|------|----------|----------|--------------|
| Administrator | `admin` | `admin123` | Full access, approvals, user management, audit trail |
| Salesman | `salesman` | `sales123` | Customers, sales orders |
| Storekeeper | `storekeeper` | `store123` | Inventory, purchases, GRN, dispatches |
| Production Manager | `production` | `prod123` | BOMs, production orders, batch completion |
| Accountant / Auditor | `accountant` | `acc123` | GST invoices, payments, expenses, reports, read-only audit review |
| Owner (read-only) | `owner` | `owner123` | Dashboard, reports, audit trail (read-only) |

---

## Testing & Verification

```powershell
# Run all backend tests (isolated in-memory SQLite)
.\.venv\Scripts\python.exe -m pytest backend/tests -v

# Build frontend for production (TypeScript check + Vite bundle)
cd frontend
npm run build
```

---

## Internship Submission Documents

- [Two-page design note](docs/DESIGN_NOTE.md)
- [Eight-minute demo video script](docs/DEMO_VIDEO_SCRIPT.md)
- [System architecture](docs/ARCHITECTURE.md)

**Demo credentials are for local evaluation only.** Change all seeded passwords and the JWT secret before using the application with any non-demo data or exposing it beyond your local machine.

## Database Backup

Create a safe online SQLite backup to `backend/data/backups/`:
```powershell
.\.venv\Scripts\python.exe backend\scripts\backup.py
```

---

## Vercel Frontend Deployment

Vercel deploys the React + Vite frontend (`frontend/dist`) as a static SPA:

- **Root Directory:** `frontend`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **SPA Routing:** Configured in `frontend/vercel.json` (`/((?!api/).*)` → `/index.html`, keeping `/api/*` excluded so missing API routes return `404` instead of HTML).
- **Environment Variable:** Set `VITE_API_BASE_URL` to your hosted FastAPI backend URL (see `frontend/.env.example`, e.g. `https://your-backend-host/api/v1`), and include your Vercel origin in backend `CORS_ORIGINS`.

> **Note:** Local SQLite (`backend/data/fooderp.db`) is not hosted by Vercel. To log in and persist data on the Vercel URL, run the FastAPI backend separately over HTTPS and point `VITE_API_BASE_URL` to it.
