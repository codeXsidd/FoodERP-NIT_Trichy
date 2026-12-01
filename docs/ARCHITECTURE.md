# FoodERP-NITTrichy — System Architecture

## 1. Modular Monolithic Design
- **Frontend (`frontend/src/`)**: Single-page React + TypeScript application communicating exclusively via `/api/v1/*` REST endpoints using Axios with JWT Bearer authentication.
- **Backend (`backend/app/`)**:
  - `core/`: Configuration (`pydantic-settings`), JWT + bcrypt security (`security.py`), and RBAC dependencies (`permissions.py`).
  - `db/`: SQLAlchemy 2.x engine with SQLite `PRAGMA foreign_keys=ON` and `PRAGMA busy_timeout=5000`, managed via Alembic migrations (`backend/alembic/`).
  - `models/`: 25 relational tables covering Users, Master Data, BOM, Immutable Inventory Ledger, Purchases/GRN, Production, Sales, GST Invoices/Dispatch, Finance/Costing, and Audit Trail.
  - `services/`: `inventory_service.py` (atomic stock balance + immutable ledger entries), `gst_service.py` (`Decimal` GST math + Indian Rupees in words), `audit_service.py` (append-only audit logging).
  - `api/routes/`: 20+ modular FastAPI routers mounted under `/api/v1`.

## 2. Role-Based Access Control (RBAC)
- `ADMIN`: Unrestricted access across all modules, order approvals, user management, and `/api/v1/audit`.
- `SALESMAN`: Customer management and Sales Order creation/submission.
- `STOREKEEPER`: Master items, inventory adjustments, Purchase Orders, GRNs, and Dispatches.
- `PRODUCTION_MANAGER`: Versioned BOMs and Production Order execution/completion.
- `ACCOUNTANT`: GST Invoice generation, Customer/Supplier Payments, Factory Expenses, Financial Reports, and read-only audit review.
- `OWNER`: Read-only access to the dashboard, reports, and audit trail; no operational writes or user administration.

## 3. Data Integrity & Accounting Guarantees
- **Moving weighted-average receipts**: accepted raw-material purchase receipts update the material average cost using `(existing quantity × existing average rate + received quantity × receipt rate) ÷ new quantity`.
- **Pre-approval stock visibility**: `GET /api/v1/sales/{order_id}/stock-check` reports requested, available and shortage quantities to support the admin's approval decision without silently converting the workflow into a hard block.
- **Immutable Inventory Ledger**: Stock balances on master tables are only modified through `record_stock_movement()`, which prevents negative stock and writes an append-only `InventoryLedger` row + `AuditLog` entry.
- **Decimal GST Precision**: All CGST/SGST/IGST computations use Python `Decimal` (`ROUND_HALF_UP`) to avoid binary floating-point rounding drift.
- **Idempotency Guards**: Production completion rejects already-completed orders, and GRN receipt requires an approved purchase order. SQLite serializes writes, but does not provide PostgreSQL-style row-level locks; concurrency limits are disclosed below.


## 4. Internship acceptance artifacts

- `backend/tests/test_nittrichy_benchmark.py` defines an API-level test for the Murukku 200 g benchmark.
- `docs/DESIGN_NOTE.md` records the simplified ER model, stock equation, BOM/variance formulas, weighted-average valuation and benchmark assumptions.
- `docs/DEMO_VIDEO_SCRIPT.md` provides a timed walkthrough intended to stay within the eight-minute video limit.

## 5. Prototype limitations to disclose

- SQLite is intended for this local prototype and should not be represented as a high-concurrency multi-user production database.
- SQLite does not implement PostgreSQL-style row-level locking; SQLAlchemy `with_for_update()` should not be described as a row lock guarantee under SQLite.
- The GST helper uses Python `Decimal`, but several ORM monetary columns still use floating-point storage. The design note records this gap; an integer-paise/decimal persistence migration is recommended before financial production use.
