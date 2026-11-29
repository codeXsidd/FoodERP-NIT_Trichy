"""Production Order, Execution, Stock Deduction, and Double-Completion Prevention tests."""


def test_production_order_lifecycle_and_idempotency(client, auth_headers):
    prod_hdr = auth_headers("production", "PRODUCTION_MANAGER")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    prod = client.post(
        "/api/v1/products",
        json={
            "code": "FG-P1",
            "name": "Ribbon Pakoda",
            "unit": "Packet",
            "selling_price": 130.0,
            "hsn_code": "21069099",
            "gst_rate": 12.0,
        },
        headers=store_hdr,
    ).json()

    rm = client.post(
        "/api/v1/raw-materials",
        json={
            "code": "RM-P1",
            "name": "Besan",
            "category": "Flour",
            "purchase_unit": "Kg",
            "base_unit": "Kg",
            "unit_conversion_ratio": 1.0,
            "average_cost": 80.0,
            "min_stock": 5.0,
        },
        headers=store_hdr,
    ).json()

    # Add opening stock: 100 Kg Besan
    adj = client.post(
        "/api/v1/inventory/adjust",
        json={"item_type": "raw_material", "item_id": rm["id"], "adjustment_type": "ADD", "quantity": 100.0, "reason": "Init"},
        headers=store_hdr,
    )
    assert adj.status_code == 201

    # Create BOM (yield 10 packets from 5 Kg Besan)
    bom = client.post(
        "/api/v1/boms",
        json={
            "product_id": prod["id"],
            "version": "v1.0",
            "expected_yield": 10.0,
            "standard_wastage_pct": 0.0,
            "is_active": True,
            "items": [{"item_type": "raw_material", "raw_material_id": rm["id"], "quantity": 5.0, "unit": "Kg"}],
        },
        headers=prod_hdr,
    ).json()

    # Create Production Order for 20 packets (needs 10 Kg Besan)
    po = client.post(
        "/api/v1/productions",
        json={"product_id": prod["id"], "bom_id": bom["id"], "planned_quantity": 20.0},
        headers=prod_hdr,
    )
    assert po.status_code == 201
    po_id = po.json()["id"]

    # Start Production
    start_resp = client.post(f"/api/v1/productions/{po_id}/start", headers=prod_hdr)
    assert start_resp.status_code == 200
    assert start_resp.json()["status"] == "IN_PROGRESS"

    # Complete Production
    comp_resp = client.post(
        f"/api/v1/productions/{po_id}/complete",
        json={
            "actual_output_qty": 20.0,
            "rejected_qty": 0.0,
            "wastage_qty": 0.5,
            "direct_labour_cost": 100.0,
            "allocated_overhead_cost": 50.0,
            "consumptions": [{"item_type": "raw_material", "item_id": rm["id"], "actual_consumed_qty": 10.0}],
        },
        headers=prod_hdr,
    )
    assert comp_resp.status_code == 200
    assert comp_resp.json()["status"] == "COMPLETED"

    # Verify stock effects: Besan 100 - 10 = 90 Kg; Ribbon Pakoda 0 + 20 = 20 Packets
    rm_after = client.get(f"/api/v1/raw-materials/{rm['id']}", headers=store_hdr).json()
    fg_after = client.get(f"/api/v1/products/{prod['id']}", headers=store_hdr).json()
    assert rm_after["current_stock"] == 90.0
    assert fg_after["current_stock"] == 20.0

    # Double-completion prevention
    dup_resp = client.post(
        f"/api/v1/productions/{po_id}/complete",
        json={"actual_output_qty": 20.0, "consumptions": []},
        headers=prod_hdr,
    )
    assert dup_resp.status_code == 400
