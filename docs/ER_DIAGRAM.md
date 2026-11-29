# FoodERP-NITTrichy — Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ SALES_ORDERS : creates
    USERS ||--o{ AUDIT_LOGS : triggers

    CUSTOMERS ||--o{ SALES_ORDERS : places
    CUSTOMERS ||--o{ INVOICES : billed_to
    CUSTOMERS ||--o{ DISPATCHES : shipped_to

    SUPPLIERS ||--o{ RAW_MATERIALS : supplies
    SUPPLIERS ||--o{ PURCHASE_ORDERS : receives
    SUPPLIERS ||--o{ GOODS_RECEIPTS : delivers

    PRODUCT_CATEGORIES ||--o{ PRODUCTS : classifies
    PRODUCTS ||--o{ BOMS : defined_by
    BOMS ||--o{ BOM_ITEMS : contains
    RAW_MATERIALS ||--o{ BOM_ITEMS : ingredient
    PACKAGING_MATERIALS ||--o{ BOM_ITEMS : packaging

    PURCHASE_ORDERS ||--o{ PURCHASE_ITEMS : lines
    PURCHASE_ORDERS ||--o{ GOODS_RECEIPTS : fulfilled_by
    GOODS_RECEIPTS ||--o{ GOODS_RECEIPT_ITEMS : lines

    PRODUCTS ||--o{ PRODUCTION_ORDERS : manufactures
    BOMS ||--o{ PRODUCTION_ORDERS : uses
    PRODUCTION_ORDERS ||--o{ PRODUCTION_CONSUMPTION : consumes
    PRODUCTION_ORDERS ||--o{ PRODUCTION_OUTPUTS : yields
    PRODUCTION_ORDERS ||--o| PRODUCTION_COSTINGS : costed_in

    SALES_ORDERS ||--o{ SALES_ORDER_ITEMS : lines
    SALES_ORDERS ||--o{ INVOICES : invoiced_as
    SALES_ORDERS ||--o{ DISPATCHES : dispatched_via
    INVOICES ||--o{ INVOICE_ITEMS : lines
    INVOICES ||--o{ PAYMENTS : settled_by
    DISPATCHES ||--o{ DISPATCH_ITEMS : lines
```
