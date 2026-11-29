"""Mandatory NIT Trichy Benchmark End-to-End Test: Murukku 200g Order-to-Audit Scenario."""

from app.models.inventory import InventoryLedger
from app.models.user import User, UserRole
from app.core.security import hash_password


def test_murukku_200g_benchmark_end_to_end(client, db_session, auth_headers):
    """Execute the full Murukku 200g benchmark across Purchase, Production, Sales, GST, Dispatch, Payment, and Reports."""
    if not db_session.query(User).filter(User.username == "owner").first():
        owner_user = User(
            username="owner",
            email="owner@test.local",
            full_name="Managing Owner",
            hashed_password=hash_password("owner123"),
            role=UserRole.OWNER,
            is_active=True,
        )
        db_session.add(owner_user)
        db_session.commit()

    admin_hdr = auth_headers("admin", "ADMIN")
    owner_hdr = auth_headers("owner", "OWNER")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")
    prod_hdr = auth_headers("production", "PRODUCTION_MANAGER")
    sales_hdr = auth_headers("salesman", "SALESMAN")
    acc_hdr = auth_headers("accountant", "ACCOUNTANT")

    # 1. Master Data Setup
    sup = client.post(
        "/api/v1/suppliers",
        json={"code": "SUP-BM", "name": "Cauvery Mills", "phone": "9842100001", "address": "Thanjavur, TN"},
        headers=store_hdr,
    ).json()

    flour = client.post(
        "/api/v1/raw-materials",
        json={"code": "RM-FLOUR", "name": "Rice Flour", "category": "Flour", "purchase_unit": "Kg", "base_unit": "Kg", "unit_conversion_ratio": 1.0, "average_cost": 42.0, "min_stock": 20.0},
        headers=store_hdr,
    ).json()
    oil = client.post(
        "/api/v1/raw-materials",
        json={"code": "RM-OIL", "name": "Cooking Oil", "category": "Oil", "purchase_unit": "L", "base_unit": "L", "unit_conversion_ratio": 1.0, "average_cost": 140.0, "min_stock": 10.0},
        headers=store_hdr,
    ).json()
    spice = client.post(
        "/api/v1/raw-materials",
        json={"code": "RM-SPICE", "name": "Spice Mix", "category": "Spice", "purchase_unit": "Kg", "base_unit": "Kg", "unit_conversion_ratio": 1.0, "average_cost": 325.0, "min_stock": 2.0},
        headers=store_hdr,
    ).json()

    pouches = client.post(
        "/api/v1/packaging-materials",
        json={"code": "PM-POUCH", "name": "Murukku 200g Pouch", "unit": "Piece", "purchase_cost": 1.75, "min_stock": 100.0},
        headers=store_hdr,
    ).json()
    cartons = client.post(
        "/api/v1/packaging-materials",
        json={"code": "PM-CARTON", "name": "Master Carton", "unit": "Piece", "purchase_cost": 14.50, "min_stock": 10.0},
        headers=store_hdr,
    ).json()

    murukku = client.post(
        "/api/v1/products",
        json={"code": "FG-MUR200", "name": "Murukku 200g", "unit": "Packet", "selling_price": 50.0, "hsn_code": "21069099", "gst_rate": 5.0, "min_stock": 20.0},
        headers=store_hdr,
    ).json()

    # 2. Opening Stock
    opening_entries = [
        ("raw_material", flour["id"], 100.0),
        ("raw_material", oil["id"], 30.0),
        ("raw_material", spice["id"], 5.0),
        ("packaging", pouches["id"], 500.0),
        ("packaging", cartons["id"], 30.0),
        ("finished_good", murukku["id"], 50.0),
    ]
    for item_type, item_id, qty in opening_entries:
        r = client.post(
            "/api/v1/inventory/adjust",
            json={"item_type": item_type, "item_id": item_id, "adjustment_type": "ADD", "quantity": qty, "reason": "Benchmark Opening Stock"},
            headers=store_hdr,
        )
        assert r.status_code == 201

    # 3. Purchase: 60 kg Flour @ Rs.45/kg -> Weighted avg = (100*42 + 60*45)/160 = 43.125/kg
    po = client.post(
        "/api/v1/purchases",
        json={
            "supplier_id": sup["id"],
            "items": [
                {
                    "item_type": "raw_material",
                    "raw_material_id": flour["id"],
                    "item_name": flour["name"],
                    "quantity": 60.0,
                    "unit": "Kg",
                    "unit_price": 45.0,
                    "tax_rate": 5.0,
                }
            ],
        },
        headers=store_hdr,
    ).json()
    client.post(f"/api/v1/purchases/{po['id']}/approve", headers=admin_hdr)

    grn_resp = client.post(
        "/api/v1/purchases/grn",
        json={
            "po_id": po["id"],
            "supplier_invoice_no": "CAU-BM-01",
            "items": [{"po_item_id": po["items"][0]["id"], "received_qty": 60.0, "accepted_qty": 60.0, "rejected_qty": 0.0}],
        },
        headers=store_hdr,
    )
    assert grn_resp.status_code == 201

    flour_after_grn = client.get(f"/api/v1/raw-materials/{flour['id']}", headers=store_hdr).json()
    assert flour_after_grn["current_stock"] == 160.0
    assert flour_after_grn["average_cost"] == 43.125

    # 4. BOM & Production: Expected 200, Actual good 188, Damaged pouches 6 (total 194), Cartons 9
    bom = client.post(
        "/api/v1/boms",
        json={
            "product_id": murukku["id"],
            "version": "v1.0",
            "expected_yield": 200.0,
            "standard_wastage_pct": 0.0,
            "is_active": True,
            "items": [
                {"item_type": "raw_material", "raw_material_id": flour["id"], "quantity": 40.0, "unit": "Kg"},
                {"item_type": "raw_material", "raw_material_id": oil["id"], "quantity": 10.5, "unit": "L"},
                {"item_type": "raw_material", "raw_material_id": spice["id"], "quantity": 1.2, "unit": "Kg"},
                {"item_type": "packaging", "packaging_material_id": pouches["id"], "quantity": 200.0, "unit": "Piece"},
                {"item_type": "packaging", "packaging_material_id": cartons["id"], "quantity": 10.0, "unit": "Piece"},
            ],
        },
        headers=prod_hdr,
    ).json()

    prod_order = client.post(
        "/api/v1/productions",
        json={"product_id": murukku["id"], "bom_id": bom["id"], "planned_quantity": 200.0},
        headers=prod_hdr,
    ).json()
    client.post(f"/api/v1/productions/{prod_order['id']}/start", headers=prod_hdr)

    comp = client.post(
        f"/api/v1/productions/{prod_order['id']}/complete",
        json={
            "actual_output_qty": 188.0,
            "rejected_qty": 0.0,
            "wastage_qty": 6.0,
            "direct_labour_cost": 1200.0,
            "allocated_overhead_cost": 600.0,
            "consumptions": [
                {"item_type": "raw_material", "item_id": flour["id"], "actual_consumed_qty": 40.0},
                {"item_type": "raw_material", "item_id": oil["id"], "actual_consumed_qty": 10.5},
                {"item_type": "raw_material", "item_id": spice["id"], "actual_consumed_qty": 1.2},
                {"item_type": "packaging", "item_id": pouches["id"], "actual_consumed_qty": 194.0},
                {"item_type": "packaging", "item_id": cartons["id"], "actual_consumed_qty": 9.0},
            ],
        },
        headers=prod_hdr,
    )
    assert comp.status_code == 200

    # Verify Costing: Total = 5855.00, Good output = 188, Cost/packet = 31.14
    costings = client.get("/api/v1/costings", headers=acc_hdr).json()
    assert len(costings) == 1
    assert costings[0]["total_production_cost"] == 5855.0
    assert costings[0]["units_produced"] == 188.0
    assert costings[0]["cost_per_unit"] == 31.14

    # Verify post-production stock balances:
    # Flour: 160 - 40 = 120; Oil: 30 - 10.5 = 19.5; Spice: 5 - 1.2 = 3.8
    # Pouches: 500 - 194 = 306; Cartons: 30 - 9 = 21; FG: 50 + 188 = 238
    assert client.get(f"/api/v1/raw-materials/{flour['id']}", headers=store_hdr).json()["current_stock"] == 120.0
    assert client.get(f"/api/v1/raw-materials/{oil['id']}", headers=store_hdr).json()["current_stock"] == 19.5
    assert client.get(f"/api/v1/raw-materials/{spice['id']}", headers=store_hdr).json()["current_stock"] == 3.8
    assert client.get(f"/api/v1/packaging-materials/{pouches['id']}", headers=store_hdr).json()["current_stock"] == 306.0
    assert client.get(f"/api/v1/packaging-materials/{cartons['id']}", headers=store_hdr).json()["current_stock"] == 21.0
    assert client.get(f"/api/v1/products/{murukku['id']}", headers=store_hdr).json()["current_stock"] == 238.0

    # 5. Sales: Retailer A (Tamil Nadu, 150 pkts) & Distributor B (Karnataka, 120 pkts -> wait: 238 in stock, 150 + 120 = 270?
    # Note: 150 dispatched = 88 remaining; 120 cannot be fully dispatched if stock is 88 unless 50+188=238, so Retailer A 150 dispatches leaving 88,
    # or we test both invoices + dispatch of 150 + partial dispatch of 88 / negative stock guard!)
    cust_a = client.post(
        "/api/v1/customers",
        json={"code": "CUST-A", "name": "Retailer A", "phone": "9840000001", "billing_address": "Trichy, TN", "state": "Tamil Nadu", "gstin": "33AAAAA1111A1Z1"},
        headers=sales_hdr,
    ).json()
    cust_b = client.post(
        "/api/v1/customers",
        json={"code": "CUST-B", "name": "Distributor B", "phone": "9845000002", "billing_address": "Bengaluru, KA", "state": "Karnataka", "gstin": "29BBBBB2222B1Z2"},
        headers=sales_hdr,
    ).json()

    so_a = client.post(
        "/api/v1/sales",
        json={"customer_id": cust_a["id"], "delivery_address": "Trichy, TN", "items": [{"product_id": murukku["id"], "quantity": 150.0, "unit_price": 50.0, "discount_pct": 0.0, "tax_rate": 5.0}]},
        headers=sales_hdr,
    ).json()
    client.post(f"/api/v1/sales/{so_a['id']}/approve", headers=admin_hdr)

    so_b = client.post(
        "/api/v1/sales",
        json={"customer_id": cust_b["id"], "delivery_address": "Bengaluru, KA", "items": [{"product_id": murukku["id"], "quantity": 120.0, "unit_price": 50.0, "discount_pct": 0.0, "tax_rate": 5.0}]},
        headers=sales_hdr,
    ).json()
    client.post(f"/api/v1/sales/{so_b['id']}/approve", headers=admin_hdr)

    # Invoices (5% GST):
    # Retailer A (TN intra-state): 150 * 50 = 7500 -> CGST 187.50 + SGST 187.50 = 375.00 -> Total 7875.00
    inv_a = client.post("/api/v1/invoices/generate", json={"sales_order_id": so_a["id"]}, headers=acc_hdr).json()
    assert inv_a["is_interstate"] is False
    assert inv_a["taxable_amount"] == 7500.0
    assert inv_a["cgst_amount"] == 187.5
    assert inv_a["sgst_amount"] == 187.5
    assert inv_a["igst_amount"] == 0.0
    assert inv_a["total_amount"] == 7875.0

    # Distributor B (KA inter-state): 120 * 50 = 6000 -> IGST 300.00 -> Total 6300.00
    inv_b = client.post("/api/v1/invoices/generate", json={"sales_order_id": so_b["id"]}, headers=acc_hdr).json()
    assert inv_b["is_interstate"] is True
    assert inv_b["taxable_amount"] == 6000.0
    assert inv_b["cgst_amount"] == 0.0
    assert inv_b["sgst_amount"] == 0.0
    assert inv_b["igst_amount"] == 300.0
    assert inv_b["total_amount"] == 6300.0

    # Dispatch Retailer A (150 packets) -> FG stock 238 - 150 = 88 packets
    dsp_a = client.post(
        "/api/v1/invoices/dispatches",
        json={"sales_order_id": so_a["id"], "invoice_id": inv_a["id"], "items": [{"product_id": murukku["id"], "quantity": 150.0, "unit": "Packet"}]},
        headers=store_hdr,
    )
    assert dsp_a.status_code == 201
    assert client.get(f"/api/v1/products/{murukku['id']}", headers=store_hdr).json()["current_stock"] == 88.0

    # Attempt to dispatch full 120 packets to Distributor B when only 88 remain -> must rollback / reject!
    dsp_b_fail = client.post(
        "/api/v1/invoices/dispatches",
        json={"sales_order_id": so_b["id"], "invoice_id": inv_b["id"], "items": [{"product_id": murukku["id"], "quantity": 120.0, "unit": "Packet"}]},
        headers=store_hdr,
    )
    assert dsp_b_fail.status_code == 400
    assert client.get(f"/api/v1/products/{murukku['id']}", headers=store_hdr).json()["current_stock"] == 88.0

    # 6. Payment: Retailer A pays Rs.4,000 -> Outstanding = 7875 - 4000 = 3875
    pay_a = client.post(
        "/api/v1/payments",
        json={"payment_type": "CUSTOMER_RECEIPT", "entity_id": cust_a["id"], "invoice_id": inv_a["id"], "amount": 4000.0, "payment_mode": "UPI", "reference_no": "UPI-BM-01"},
        headers=acc_hdr,
    )
    assert pay_a.status_code == 201
    assert client.get(f"/api/v1/customers/{cust_a['id']}", headers=acc_hdr).json()["current_balance"] == 3875.0
    assert client.get(f"/api/v1/customers/{cust_b['id']}", headers=acc_hdr).json()["current_balance"] == 6300.0

    # 7. Expenses: Labour 1200, Gas & Power 600
    assert client.post("/api/v1/expenses", json={"category": "Labour", "description": "Murukku batch labour", "amount": 1200.0}, headers=acc_hdr).status_code == 201
    assert client.post("/api/v1/expenses", json={"category": "Utilities", "description": "Gas and power", "amount": 600.0}, headers=acc_hdr).status_code == 201

    # 8. Verify Stock Ledger completeness (6 opening + 1 GRN + 5 material issue + 1 prod output + 1 dispatch = 14 ledger rows)
    ledger_count = db_session.query(InventoryLedger).count()
    assert ledger_count == 14

    # 9. Verify Owner & Accountant/Auditor read access + CSV & PDF Reports
    assert client.get("/api/v1/audit", headers=owner_hdr).status_code == 200
    assert client.get("/api/v1/audit", headers=acc_hdr).status_code == 200
    assert client.get("/api/v1/audit", headers=sales_hdr).status_code == 403

    gst = client.get("/api/v1/reports/gst-summary", headers=owner_hdr).json()
    assert gst["invoice_count"] == 2
    assert gst["total_taxable_value"] == 13500.0
    assert gst["total_tax_collected"] == 675.0
    assert gst["grand_total"] == 14175.0

    for csv_ep in [
        "/api/v1/reports/sales/csv",
        "/api/v1/reports/purchases/csv",
        "/api/v1/reports/stock-summary/csv",
        "/api/v1/reports/inventory/csv",
        "/api/v1/reports/production-variance/csv",
        "/api/v1/reports/collections/csv",
        "/api/v1/reports/outstanding/csv",
    ]:
        r = client.get(csv_ep, headers=owner_hdr)
        assert r.status_code == 200
        assert "text/csv" in r.headers["content-type"]

    pdf_resp = client.get("/api/v1/reports/audit-summary/pdf", headers=owner_hdr)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF-1.4")
