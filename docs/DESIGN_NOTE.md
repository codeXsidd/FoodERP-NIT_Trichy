# FoodERP-NITTrichy — Design Note

**Project:** Order-to-Audit System for a Small Food Manufacturer  
**Prepared for:** Centre for Digital Infrastructure, NIT Tiruchirappalli  
**Implementation:** React + TypeScript, FastAPI, SQLAlchemy 2.x, Alembic and local SQLite

## 1. Architecture

FoodERP is a modular monolith. The React single-page application calls versioned REST endpoints through a centralized Axios client. FastAPI validates requests, authenticates users, applies role checks and delegates business operations to SQLAlchemy-backed modules. SQLite stores the operational records at `backend/data/fooderp.db`; no database service or cloud API is required.

The main modules are master data, purchases/GRN, inventory, BOM, production, sales, invoicing/dispatch, payments, costing, reports and audit. Database schema changes are managed with Alembic migrations. The local SQLite deployment is intended for the internship prototype and a single-machine demonstration; SQLite is not presented as a horizontally scalable multi-user production database.

## 2. Simplified data model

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
    PRODUCTS ||--o{ BOMS : defined_by
    BOMS ||--|{ BOM_ITEMS : contains
    PRODUCTS ||--o{ PRODUCTION_ORDERS : produced
    BOMS ||--o{ PRODUCTION_ORDERS : planned_from
    PRODUCTION_ORDERS ||--o{ PRODUCTION_CONSUMPTION : consumes
    PRODUCTION_ORDERS ||--o{ PRODUCTION_OUTPUTS : yields
```

The inventory ledger records movements for raw materials, packaging and finished goods with item type/id, source document, quantity in/out, running balance, unit cost and actor. The ledger's polymorphic item reference is resolved using the item type and item ID rather than a single foreign key. Audit logs record user actions and related business entities.

## 3. Stock and BOM calculations

For each item:

**Closing stock = Opening stock + receipts + production output + returns − material issues − dispatches − other approved deductions.**

Every posted movement is written as a ledger row and updates the corresponding current balance in the same SQLAlchemy transaction. Insufficient stock is rejected before the balance is changed. GRN receipts use the purchase item and GRN number as the source reference. Production issues and output use the production order and batch reference; dispatch uses the dispatch and sales order reference.

For a production order:

**Planned material quantity = BOM quantity × planned output ÷ BOM expected yield.**

Actual consumption is recorded per raw material and packaging item. Yield variance is:

**Yield variance % = (Actual good output − Expected output) ÷ Expected output × 100.**

Consumption variance is:

**Consumption variance % = (Actual consumption − Planned consumption) ÷ Planned consumption × 100.**

The benchmark treats the six damaged pouches as consumed packaging: 188 good packets plus six damaged pouches means 194 pouches issued. Nine cartons are recorded as used.

## 4. Costing and valuation method

Raw materials use moving weighted-average valuation on accepted purchase receipts:

**New average rate = (Existing quantity × Existing average rate + Received quantity × Receipt rate) ÷ Quantity after receipt.**

Packaging is valued at its recorded purchase cost for the benchmark. Batch cost is the sum of actual raw-material cost, actual packaging cost, direct labour and allocated gas/power overhead. Cost per good packet is:

**Cost per packet = Total batch cost ÷ Actual good packets produced.**

For the benchmark, flour average cost becomes `((100 × ₹42) + (60 × ₹45)) ÷ 160 = ₹43.125/kg`.

## 5. Mandatory benchmark results

| Check | Expected result |
|---|---:|
| Flour after purchase and issue | 120 kg |
| Oil after production issue | 19.5 L |
| Spice mix after production issue | 3.8 kg |
| Pouches after production issue | 306 pieces |
| Cartons after production issue | 21 pieces |
| Finished goods after production | 238 packets |
| Finished goods after Retailer A dispatch | 88 packets |
| Yield variance | −6% |
| Oil consumption variance | +5% |
| Retailer A taxable value | ₹7,500 |
| CGST and SGST | ₹187.50 each |
| Retailer A invoice total | ₹7,875 |
| Retailer A outstanding after ₹4,000 receipt | ₹3,875 |
| Distributor B shortage | 32 packets |
| Batch cost / cost per good packet | ₹5,855 / approximately ₹31.14 |

The exercise uses the problem statement's assumed 5% GST rate. The application separates intra-state CGST/SGST from inter-state IGST based on place of supply; this benchmark calculation is not a claim that the prototype independently validates every statutory GST rule.

## 6. Assumptions and limitations

- Benchmark records are dummy records only; no real customer or company data is used.
- Retailer A is in Tamil Nadu; Distributor B is in Karnataka.
- The six damaged pouches are included in packaging consumption, not in good finished output.
- The system blocks the Distributor B approval while available stock is 88 and requested stock is 120; the shortage response reports 32 packets.
- GST arithmetic is calculated with Python `Decimal` and rounded to paise in the GST helper. **The current ORM schema still stores several monetary fields as SQLAlchemy/SQLite floating-point columns.** This is a known precision limitation against the problem statement's preferred integer-paise/decimal persistence requirement and should be migrated before financial production use.
- SQLite serializes writes at database level; SQLAlchemy `with_for_update()` does not provide PostgreSQL-style row locking in SQLite. The local prototype must not be represented as proven for high-concurrency multi-user deployment.
- Statutory e-invoicing, e-way bills and government portal integration are outside this local prototype.
