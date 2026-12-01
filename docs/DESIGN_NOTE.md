# FoodERP-NITTrichy — Design Note

**Project:** Order-to-Audit Management System for a Small-Scale South Indian Packaged Food Manufacturer  
**Institution:** Centre for Digital Infrastructure, NIT Tiruchirappalli

## 1. Architecture

FoodERP is a modular monolith. The React 18 + TypeScript + Vite frontend calls versioned FastAPI REST endpoints using Axios and JWT bearer authentication. FastAPI validates requests with Pydantic, enforces role checks and uses SQLAlchemy 2.x to persist records in local SQLite. Alembic manages schema changes. The local SQLite setup is intended for the internship prototype and single-machine demonstration, not high-concurrency production deployment.

Core modules are master data, purchases/GRN, inventory, BOM, production, sales, GST invoicing, dispatch, payments, expenses, costing, reports and audit.

## 2. Data Model (simplified)

```mermaid
erDiagram
    USERS ||--o{ SALES_ORDERS : creates
    CUSTOMERS ||--o{ SALES_ORDERS : places
    SALES_ORDERS ||--|{ SALES_ORDER_ITEMS : contains
    PRODUCTS ||--o{ SALES_ORDER_ITEMS : ordered
    SALES_ORDERS ||--o| INVOICES : billed
    INVOICES ||--|{ INVOICE_ITEMS : contains
    INVOICES ||--o{ PAYMENTS : receives
    SUPPLIERS ||--o{ PURCHASE_ORDERS : supplies
    PURCHASE_ORDERS ||--|{ PURCHASE_ITEMS : contains
    PURCHASE_ORDERS ||--o{ GOODS_RECEIPTS : received
    PRODUCTS ||--o{ BOMS : recipe
    BOMS ||--|{ BOM_ITEMS : contains
    PRODUCTION_ORDERS ||--o{ PRODUCTION_CONSUMPTION : consumes
    PRODUCTION_ORDERS ||--o{ PRODUCTION_OUTPUTS : yields
```

The inventory ledger stores item type/id, source reference, quantity in/out, running balance, unit cost and actor. Audit logs store the user action and affected entity. The ledger's item reference is polymorphic: item type plus item ID identifies the corresponding raw material, packaging material or finished product.

## 3. Inventory, BOM and Costing Rules

**Closing quantity = Opening quantity + receipts + production output + returns − material issues − dispatches − other approved deductions.**

Stock changes pass through `record_stock_movement()`, which validates non-negative quantities and available balance, updates the master balance and writes a ledger entry plus audit event in the same database transaction.

**Planned material quantity = BOM quantity × planned output ÷ BOM expected yield.**

**Yield variance % = (Actual good output − Expected output) ÷ Expected output × 100.**

**Material consumption variance % = (Actual consumption − Planned consumption) ÷ Planned consumption × 100.**

Raw-material purchase receipts use moving weighted-average valuation:

**New average rate = (Existing quantity × Existing average rate + Accepted receipt quantity × Receipt rate) ÷ New quantity.**

The current implementation updates this average for raw materials. Packaging remains valued at its configured purchase cost. Batch cost adds actual raw-material cost, actual packaging cost, direct labour and allocated overhead. Cost per good packet is total batch cost divided by actual good output.

For the flour benchmark: `((100 × ₹42) + (60 × ₹45)) ÷ 160 = ₹43.125/kg`.

## 4. Mandatory Murukku 200 g Benchmark

| Check | Expected |
|---|---:|
| Flour closing stock | 120 kg |
| Oil closing stock | 19.5 L |
| Spice closing stock | 3.8 kg |
| Pouches closing stock | 306 |
| Cartons closing stock | 21 |
| Finished goods after production | 238 packets |
| Finished goods after Retailer A dispatch | 88 packets |
| Yield variance | −6% |
| Oil consumption variance | +5% |
| Retailer A taxable value | ₹7,500 |
| CGST / SGST | ₹187.50 each |
| Retailer A invoice total | ₹7,875 |
| Outstanding after ₹4,000 receipt | ₹3,875 |
| Distributor B shortage | 32 packets |
| Batch cost / unit cost | ₹5,855 / about ₹31.14 |

The six damaged pouches are counted as consumed packaging, so 188 good packets plus six damaged pouches means 194 pouches issued. Nine cartons are recorded as consumed. The pre-approval stock-check endpoint reports 120 requested, 88 available and 32 short for Distributor B; the Admin retains the business decision to approve or hold the order.

The benchmark uses the exercise's assumed 5% GST rate. Intra-state supplies split tax into CGST/SGST; inter-state supplies use IGST in the exercise. This is not a claim of statutory GST filing certification.

## 5. Roles and Limitations

- **Admin:** Full access, approvals, user provisioning and audit.
- **Owner:** Read-only access to dashboard, reports and audit trail.
- **Salesman:** Customer and sales-order entry/submission.
- **Storekeeper:** Stock, material, purchase/GRN and dispatch operations.
- **Production Manager:** BOM and production execution.
- **Accountant / Auditor:** Invoices, receipts/payments, expenses and financial reports, with read-only audit review.

Known prototype limitations: several monetary database columns still use floating-point storage even though GST arithmetic uses Python `Decimal`; migrate persisted money to integer paise or fixed-precision decimal before financial production use. SQLite does not provide PostgreSQL-style row-level locking, so SQLAlchemy `with_for_update()` is not a high-concurrency lock guarantee. E-invoicing, e-way bill and government portal integration are outside this prototype.
