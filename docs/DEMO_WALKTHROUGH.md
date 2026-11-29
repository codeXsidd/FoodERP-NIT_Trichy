# FoodERP-NITTrichy — Demo Walkthrough Script & Test Logins

## Test Login Credentials (Seeded)
| Role | Username | Password |
|------|----------|----------|
| Administrator | `admin` | `admin123` |
| Owner | `owner` | `owner123` |
| Salesman | `salesman` | `sales123` |
| Storekeeper | `storekeeper` | `store123` |
| Production Supervisor | `production` | `prod123` |
| Accountant / Auditor | `accountant` | `acc123` |

## 5-Minute Demo Video Walkthrough Script
1. **System Startup & Login (0:00–0:45):**
   - Start FastAPI backend (`uvicorn app.main:app --app-dir backend --reload --port 8000`) and Vite frontend (`npm run dev`).
   - Open `http://localhost:5173`, sign in as `admin` / `admin123`, and tour the **Executive Dashboard** KPIs and Recharts visualizations.
2. **Procurement & Weighted-Average Valuation (0:45–1:45):**
   - Navigate to **Purchases & GRN**, create a Purchase Order for Flour, approve as Admin, and post the **Goods Receipt Note (GRN)**.
   - Open **Inventory Ledger** to show the immutable `PURCHASE_RECEIPT` entry and updated weighted-average rate.
3. **Production Run & Batch Costing (1:45–2:45):**
   - Open **Bill of Materials** to show versioned recipe costing.
   - Go to **Production Runs**, start a batch, and complete it with actual material/packaging usage, wastage, labour, and overhead.
   - Open **Batch Costings** to show total batch cost, cost per packet, and BOM variance.
4. **Sales-to-Dispatch & GST Invoicing (2:45–4:00):**
   - Create and submit a **Sales Order** for a Tamil Nadu customer and a Karnataka customer; approve as Admin.
   - Open **GST Invoices**, issue both invoices, and view the tax breakdown (CGST+SGST vs IGST).
   - Open **Dispatches** to dispatch the order and show automatic finished goods deduction in **Inventory Ledger**.
5. **Payments, Reports & Audit Trail (4:00–5:00):**
   - Record a partial customer receipt in **Payments** and verify reduced outstanding balance.
   - Open **Reports & CSV** to download CSV registers and the **Order-to-Audit PDF Summary**.
   - Sign in as `owner` or `accountant` and open **Audit Trail** to verify full end-to-end traceability.
