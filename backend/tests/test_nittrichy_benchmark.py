"""End-to-end acceptance test for the NIT Trichy Murukku 200 g benchmark.

The test drives the public API using the same sequence as the required demo.
It uses the isolated temporary SQLite database from conftest.py.
"""

import pytest

from app.models.finance import Expense, ProductionCosting\nfrom app.models.inventory import InventoryLedger\nfrom app.models.invoice import Invoice\nfrom app.models.master import (
    Customer,
    PackagingMaterial,
    Product,
    RawMaterial,
    Supplier,
)
from app.services.inventory_service import record_stock_movement


def test_nittrichy_murukku_200g_benchmark(client, db_session, auth_headers):
    admin = auth_headers("admin", "ADMIN")
    salesman = auth_headers("salesman", "SALESMAN")
    storekeeper = auth_headers("storekeeper", "STOREKEEPER")
    production = auth_headers("production", "PRODUCTION_MANAGER")
    accountant = auth_headers("accountant", "ACCOUNTANT")

    # 1. Create only the dummy master data required by the published benchmark.
    supplier = Supplier(
        code="BEN-SUP-001",
        name="Benchmark Flour & Foods Supplier",
        phone="9000000001",
        address="Dummy address, Tamil Nadu",
        payment_terms="Cash",
        opening_balance=0.0,
        current_balance=0.0,
        status="ACTIVE",
    )
    retailer = Customer(
        code="BEN-CUST-TN",
        name="Retailer A",
        phone="9000000002",
        billing_address="Dummy address, Tamil Nadu",
        shipping_address="Dummy address, Tamil Nadu",
        state="Tamil Nadu",
        credit_limit=50000.0,
        opening_balance=0.0,
        current_balance=0.0,
        status="ACTIVE",
    )
    distributor = Customer(
        code="BEN-CUST-KA",
        name="Distributor B",
        phone="9000000003",
        billing_address="Dummy address, Karnataka",
        shipping_address="Dummy address, Karnataka",
        state="Karnataka",
        credit_limit=50000.0,
        opening_balance=0.0,
        current_balance=0.0,
        status="ACTIVE",
    )
    db_session.add_all([supplier, retailer, distributor])
    db_session.commit()

    flour = RawMaterial(
        code="BEN-RM-FLOUR",
        name="Flour",
        category="Flour",
        purchase_unit="kg",
        base_unit="kg",
        unit_conversion_ratio=1.0,
        average_cost=42.0,
        min_stock=0.0,
        current_stock=0.0,
        supplier_id=supplier.id,
        status="ACTIVE",
    )
    oil = RawMaterial(
        code="BEN-RM-OIL",
        name="Cooking oil",
        category="Oil",
        purchase_unit="litre",
        base_unit="litre",
        unit_conversion_ratio=1.0,
        average_cost=140.0,
        min_stock=0.0,
        current_stock=0.0,
        supplier_id=supplier.id,
        status="ACTIVE",
    )
    spice = RawMaterial(
        code="BEN-RM-SPICE",
        name="Salt and spice mix",
        category="Seasoning",
        purchase_unit="kg",
        base_unit="kg",
        unit_conversion_ratio=1.0,
        average_cost=200.0,
        min_stock=0.0,
        current_stock=0.0,
        supplier_id=supplier.id,
        status="ACTIVE",
    )
    pouch = PackagingMaterial(
        code="BEN-PM-POUCH",
        name="Murukku 200 g pouch",
        unit="piece",
        purchase_cost=2.50,
        min_stock=0.0,
        current_stock=0.0,
        status="ACTIVE",
    )
    carton = PackagingMaterial(
        code="BEN-PM-CARTON",
        name="Carton (20 packets)",
        unit="piece",
        purchase_cost=15.0,
        min_stock=0.0,
        current_stock=0.0,
        status="ACTIVE",
    )
    product = Product(
        code="BEN-FG-MUR-200",
        name="Murukku 200 g",
        description="NIT Trichy benchmark finished good",
        sku="BEN-SKU-MUR-200",
        unit="Packet",
        selling_price=50.0,
        hsn_code="21069099",
        gst_rate=5.0,
        min_stock=0.0,
        current_stock=0.0,
        status="ACTIVE",
    )
    db_session.add_all([flour, oil, spice, pouch, carton, product])
    db_session.commit()

    # Opening balances: flour 100 kg, oil 30 L, spice 5 kg,
    # pouches 500, cartons 30, finished goods 50 packets.
    opening = [
        ("raw_material", flour.id, 100.0, 42.0),
        ("raw_material", oil.id, 30.0, 140.0),
        ("raw_material", spice.id, 5.0, 200.0),
        ("packaging", pouch.id, 500.0, 2.50),
        ("packaging", carton.id, 30.0, 15.0),
        ("finished_good", product.id, 50.0, 0.0),
    ]
    for item_type, item_id, quantity, unit_cost in opening:
        record_stock_movement(
            db=db_session,
            item_type=item_type,
            item_id=item_id,
            transaction_type="OPENING_STOCK",
            quantity_in=quantity,
            quantity_out=0.0,
            unit_cost=unit_cost,
            created_by="admin",
            reference_document="NIT-BENCHMARK-OPENING",
        )
    db_session.commit()

    # 2. Purchase 60 kg of flour at ₹45/kg; approve and receive it via a GRN.
    po_response = client.post(
        "/api/v1/purchases",
        headers=storekeeper,
        json={
            "supplier_id": supplier.id,
            "notes": "NIT Trichy benchmark: 60 kg flour at ₹45/kg",
            "items": [{
                "item_type": "raw_material",
                "raw_material_id": flour.id,
                "item_name": "Flour",
                "quantity": 60.0,
                "unit": "kg",
                "unit_price": 45.0,
                "tax_rate": 0.0,
            }],
        },
    )
    assert po_response.status_code == 201, po_response.text
    po = po_response.json()

    approved_po = client.post(f"/api/v1/purchases/{po['id']}/approve", headers=admin)
    assert approved_po.status_code == 200, approved_po.text

    grn_response = client.post(
        "/api/v1/purchases/grn",
        headers=storekeeper,
        json={
            "po_id": po["id"],
            "supplier_invoice_no": "NIT-BENCHMARK-FLOUR-60",
            "notes": "Accepted in full",
            "items": [{
                "po_item_id": po["items"][0]["id"],
                "received_qty": 60.0,
                "accepted_qty": 60.0,
                "rejected_qty": 0.0,
            }],
        },
    )
    assert grn_response.status_code == 201, grn_response.text

    db_session.refresh(flour)
    assert flour.current_stock == pytest.approx(160.0)
    assert flour.average_cost == pytest.approx(43.125)

    # 3. Create a one-batch BOM: 40 kg flour, 10 L oil, 1.2 kg spice,
    # 200 pouches and 10 cartons for 200 expected packets.
    bom_response = client.post(
        "/api/v1/boms",
        headers=production,
        json={
            "product_id": product.id,
            "version": "NIT-BENCHMARK-v1",
            "expected_yield": 200.0,
            "standard_wastage_pct": 0.0,
            "is_active": True,
            "notes": "Mandatory NIT Trichy Murukku 200 g benchmark BOM",
            "items": [
                {"item_type": "raw_material", "raw_material_id": flour.id, "quantity": 40.0, "unit": "kg"},
                {"item_type": "raw_material", "raw_material_id": oil.id, "quantity": 10.0, "unit": "litre"},
                {"item_type": "raw_material", "raw_material_id": spice.id, "quantity": 1.2, "unit": "kg"},
                {"item_type": "packaging", "packaging_material_id": pouch.id, "quantity": 200.0, "unit": "piece"},
                {"item_type": "packaging", "packaging_material_id": carton.id, "quantity": 10.0, "unit": "piece"},
            ],
        },
    )
    assert bom_response.status_code == 201, bom_response.text
    bom = bom_response.json()

    # 4. Create and complete the production run with actual consumption.
    production_response = client.post(
        "/api/v1/productions",
        headers=production,
        json={
            "product_id": product.id,
            "bom_id": bom["id"],
            "planned_quantity": 200.0,
            "notes": "NIT Trichy mandatory benchmark batch",
        },
    )
    assert production_response.status_code == 201, production_response.text
    production_order = production_response.json()

    labour_expense = client.post(
        "/api/v1/expenses",
        headers=accountant,
        json={
            "category": "SALARIES",
            "description": "NIT benchmark direct labour",
            "amount": 1200.0,
            "payment_mode": "CASH",
            "reference_no": "NIT-BENCHMARK-LABOUR",
        },
    )
    assert labour_expense.status_code == 201, labour_expense.text
    overhead_expense = client.post(
        "/api/v1/expenses",
        headers=accountant,
        json={
            "category": "UTILITIES",
            "description": "NIT benchmark gas and power",
            "amount": 600.0,
            "payment_mode": "CASH",
            "reference_no": "NIT-BENCHMARK-UTILITIES",
        },
    )
    assert overhead_expense.status_code == 201, overhead_expense.text

    completion_response = client.post(
        f"/api/v1/productions/{production_order['id']}/complete",
        headers=production,
        json={
            "actual_output_qty": 188.0,
            "rejected_qty": 0.0,
            "wastage_qty": 0.0,
            "batch_number": "NIT-BENCHMARK-BATCH-001",
            "direct_labour_cost": 1200.0,
            "allocated_overhead_cost": 600.0,
            "consumptions": [
                {"item_type": "raw_material", "item_id": flour.id, "actual_consumed_qty": 40.0},
                {"item_type": "raw_material", "item_id": oil.id, "actual_consumed_qty": 10.5},
                {"item_type": "raw_material", "item_id": spice.id, "actual_consumed_qty": 1.2},
                # 188 good packets plus 6 damaged pouches = 194 pouches consumed.
                {"item_type": "packaging", "item_id": pouch.id, "actual_consumed_qty": 194.0},
                {"item_type": "packaging", "item_id": carton.id, "actual_consumed_qty": 9.0},
            ],
        },
    )
    assert completion_response.status_code == 200, completion_response.text

    db_session.refresh(flour)
    db_session.refresh(oil)
    db_session.refresh(spice)
    db_session.refresh(pouch)
    db_session.refresh(carton)
    db_session.refresh(product)

    # 5. Verify post-production balances and variances.
    assert flour.current_stock == pytest.approx(120.0)
    assert oil.current_stock == pytest.approx(19.5)
    assert spice.current_stock == pytest.approx(3.8)
    assert pouch.current_stock == pytest.approx(306.0)
    assert carton.current_stock == pytest.approx(21.0)
    assert product.current_stock == pytest.approx(238.0)

    yield_variance_pct = ((188.0 - 200.0) / 200.0) * 100.0
    oil_variance_pct = ((10.5 - 10.0) / 10.0) * 100.0
    assert yield_variance_pct == pytest.approx(-6.0)
    assert oil_variance_pct == pytest.approx(5.0)

    # 6. Retailer A orders 150 packets: approve, invoice at 5% intra-state GST,
    # and dispatch. After dispatch, 88 finished packets must remain.
    retailer_order = client.post(
        "/api/v1/sales",
        headers=salesman,
        json={
            "customer_id": retailer.id,
            "delivery_address": retailer.shipping_address,
            "notes": "NIT Trichy benchmark Retailer A",
            "items": [{
                "product_id": product.id,
                "quantity": 150.0,
                "unit_price": 50.0,
                "discount_pct": 0.0,
                "tax_rate": 5.0,
            }],
        },
    )
    assert retailer_order.status_code == 201, retailer_order.text
    retailer_order_id = retailer_order.json()["id"]

    submitted = client.post(f"/api/v1/sales/{retailer_order_id}/submit", headers=salesman)
    assert submitted.status_code == 200, submitted.text
    approved = client.post(f"/api/v1/sales/{retailer_order_id}/approve", headers=admin)
    assert approved.status_code == 200, approved.text

    invoice_response = client.post(
        "/api/v1/invoices/generate",
        headers=accountant,
        json={"sales_order_id": retailer_order_id, "notes": "NIT Trichy benchmark invoice"},
    )
    assert invoice_response.status_code == 201, invoice_response.text
    invoice = invoice_response.json()

    assert invoice["taxable_amount"] == pytest.approx(7500.0)
    assert invoice["cgst_amount"] == pytest.approx(187.50)
    assert invoice["sgst_amount"] == pytest.approx(187.50)
    assert invoice["igst_amount"] == pytest.approx(0.0)
    assert invoice["total_amount"] == pytest.approx(7875.0)

    dispatch_response = client.post(
        "/api/v1/invoices/dispatches",
        headers=storekeeper,
        json={
            "sales_order_id": retailer_order_id,
            "invoice_id": invoice["id"],
            "items": [{"product_id": product.id, "quantity": 150.0, "unit": "Packet"}],
            "notes": "Retailer A benchmark dispatch",
        },
    )
    assert dispatch_response.status_code == 201, dispatch_response.text
    db_session.refresh(product)
    assert product.current_stock == pytest.approx(88.0)

    # 7. Distributor B requests 120 packets from Karnataka. Approval must report
    # the exact 32-packet shortage rather than silently accepting the order.
    distributor_order = client.post(
        "/api/v1/sales",
        headers=salesman,
        json={
            "customer_id": distributor.id,
            "delivery_address": distributor.shipping_address,
            "notes": "NIT Trichy benchmark Distributor B",
            "items": [{
                "product_id": product.id,
                "quantity": 120.0,
                "unit_price": 50.0,
                "discount_pct": 0.0,
                "tax_rate": 5.0,
            }],
        },
    )
    assert distributor_order.status_code == 201, distributor_order.text
    distributor_order_id = distributor_order.json()["id"]

    submitted_b = client.post(f"/api/v1/sales/{distributor_order_id}/submit", headers=salesman)
    assert submitted_b.status_code == 200, submitted_b.text
    stock_check = client.get(f"/api/v1/sales/{distributor_order_id}/stock-check", headers=admin)
    assert stock_check.status_code == 200, stock_check.text
    assert stock_check.json()["sufficient"] is False
    shortage = stock_check.json()["items"][0]
    assert shortage["requested_quantity"] == pytest.approx(120.0)
    assert shortage["available_quantity"] == pytest.approx(88.0)
    assert shortage["shortage_quantity"] == pytest.approx(32.0)
    db_session.refresh(product)
    assert product.current_stock == pytest.approx(88.0)

    # 8. Retailer A pays ₹4,000. The remaining invoice/customer outstanding is ₹3,875.
    payment_response = client.post(
        "/api/v1/payments",
        headers=accountant,
        json={
            "payment_type": "CUSTOMER_RECEIPT",
            "entity_id": retailer.id,
            "invoice_id": invoice["id"],
            "amount": 4000.0,
            "payment_mode": "BANK_TRANSFER",
            "reference_no": "NIT-BENCHMARK-PAYMENT-001",
            "notes": "Retailer A benchmark collection",
        },
    )
    assert payment_response.status_code == 201, payment_response.text

    db_session.refresh(retailer)
    db_session.refresh(product)
    invoice_row = db_session.query(Invoice).filter_by(id=invoice["id"]).one()
    costing_row = db_session.query(ProductionCosting).filter_by(
        production_order_id=production_order["id"]
    ).one()

    assert retailer.current_balance == pytest.approx(3875.0)
    assert invoice_row.outstanding_amount == pytest.approx(3875.0)
    assert costing_row.total_production_cost == pytest.approx(5855.0)
    assert costing_row.cost_per_unit == pytest.approx(31.14)
    assert costing_row.yield_variance_pct == pytest.approx(-6.0)
    assert costing_row.consumption_variances["raw_material:Cooking oil"]["variance_pct"] == pytest.approx(5.0)
    assert db_session.query(Expense).count() == 2

    # 9. Verify reconciliation exports and executive PDF report.
    gst_summary = client.get("/api/v1/reports/gst-summary", headers=accountant)
    assert gst_summary.status_code == 200, gst_summary.text
    assert gst_summary.json()["total_taxable_value"] == pytest.approx(7500.0)
    assert gst_summary.json()["total_cgst"] == pytest.approx(187.50)
    assert gst_summary.json()["total_sgst"] == pytest.approx(187.50)
    assert gst_summary.json()["grand_total"] == pytest.approx(7875.0)

    for report_path in [
        "/api/v1/reports/sales/csv",
        "/api/v1/reports/purchases/csv",
        "/api/v1/reports/stock-summary/csv",
        "/api/v1/reports/inventory/csv",
        "/api/v1/reports/production-variance/csv",
        "/api/v1/reports/collections/csv",
        "/api/v1/reports/outstanding/csv",
    ]:
        report_response = client.get(report_path, headers=accountant)
        assert report_response.status_code == 200, f"{report_path}: {report_response.text}"
        assert "text/csv" in report_response.headers["content-type"]

    pdf_response = client.get("/api/v1/reports/audit-summary/pdf", headers=accountant)
    assert pdf_response.status_code == 200, pdf_response.text
    assert pdf_response.content.startswith(b"%PDF-1.4")

    # 10. Check that every required stock movement has a source ledger record.
    from app.models.inventory import InventoryLedger

    ledger = db_session.query(InventoryLedger).all()
    assert any(x.transaction_type == "PURCHASE_RECEIPT" and x.item_id == flour.id and x.quantity_in == 60.0 for x in ledger)
    assert any(x.transaction_type == "MATERIAL_ISSUE" and x.item_id == flour.id and x.quantity_out == 40.0 for x in ledger)
    assert any(x.transaction_type == "PRODUCTION_OUTPUT" and x.item_id == product.id and x.quantity_in == 188.0 for x in ledger)
    assert any(x.transaction_type == "SALES_DISPATCH" and x.item_id == product.id and x.quantity_out == 150.0 for x in ledger)
