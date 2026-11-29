# FoodERP-NITTrichy — Design Note

**Project:** Order-to-Audit Management System for a Small-Scale South Indian Packaged Food Manufacturer  
**Institution:** Centre for Digital Infrastructure, NIT Tiruchirappalli

---

## 1. Architectural Overview
FoodERP-NITTrichy is engineered as a **modular monolithic application**:
- **Presentation Layer:** React 18 + TypeScript + Vite SPA communicating solely through REST APIs (`/api/v1/*`) with Axios and JWT Bearer authentication.
- **Application Layer:** Python FastAPI with Pydantic v2 validation, SQLAlchemy 2.x ORM, and role-based access dependencies (`ADMIN`, `OWNER`, `SALESMAN`, `STOREKEEPER`, `PRODUCTION_MANAGER`, `ACCOUNTANT`).
- **Persistence Layer:** Local SQLite (`backend/data/fooderp.db`) configured with `PRAGMA foreign_keys=ON` and `PRAGMA busy_timeout=5000`. Schema evolution is strictly governed by Alembic migrations.

## 2. Core Accounting & Inventory Invariants
1. **Immutable Inventory Ledger:** Stock balances on `products`, `raw_materials`, and `packaging_materials` are never mutated ad-hoc. Every `OPENING_STOCK`, `PURCHASE_RECEIPT`, `MATERIAL_ISSUE`, `PRODUCTION_OUTPUT`, `SALES_DISPATCH`, and `STOCK_ADJUSTMENT` passes through `record_stock_movement()` inside a transaction with row locking (`with_for_update()`), preventing negative stock and recording an immutable `inventory_ledger` entry plus an `audit_logs` record.
2. **Weighted-Average Raw Material Valuation:** Upon Goods Receipt Note (GRN) posting, raw material and packaging unit costs are recalculated prior to stock increment:
   $$\text{New Avg Cost} = \frac{(\text{Old Qty} \times \text{Old Avg}) + (\text{Accepted Qty} \times \text{PO Unit Price})}{\text{Old Qty} + \text{Accepted Qty}}$$
   Rates are retained to 4 decimal places (e.g., `₹43.125/kg`) to avoid compounding rounding drift during material issues.
3. **Batch Production Costing & Variance:** Production completion combines actual consumed raw materials (at weighted-average rate), actual packaging (including damaged pouches and cartons), direct labour, and allocated overhead, dividing by **good output units** (`5855 / 188 = ₹31.1436...`, rounded to `₹31.14` using 2-decimal `round()`). Variance is computed against the active BOM standard unit cost.
4. **Decimal GST Precision (Exercise Rate Note):** Tax calculations (`calculate_gst()`) use Python `Decimal` (`ROUND_HALF_UP`) to split intra-state (Tamil Nadu) supplies into equal CGST + SGST and inter-state supplies into IGST. *Note: Benchmark tests use the supplied 5% exercise rate; actual HSN GST slabs in production are configurable per product and do not constitute statutory GST filing certification.*

## 3. Role-Based Authorization Matrix
- **Admin:** Full system control, order/PO approvals, user provisioning, audit trail.
- **Owner:** Executive oversight, dashboard, all financial/audit reports, read-only audit trail.
- **Salesman:** Customer master & sales order entry/submission.
- **Storekeeper:** Material master, stock adjustments, PO creation, GRN posting, dispatches.
- **Production Supervisor (`PRODUCTION_MANAGER`):** Versioned BOMs, production planning, batch execution & completion.
- **Accountant / Auditor (`ACCOUNTANT`):** GST invoicing, receipts/payments, expenses, financial reports, read-only audit trail.
