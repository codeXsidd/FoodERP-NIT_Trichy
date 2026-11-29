"""Inventory Ledger & Stock Adjustment tests."""


def test_inventory_adjustment_and_negative_stock_prevention(client, auth_headers):
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    # Create a raw material
    rm_resp = client.post(
        "/api/v1/raw-materials",
        json={
            "code": "RM-T1",
            "name": "Test Rice Flour",
            "category": "Flour",
            "purchase_unit": "Kg",
            "base_unit": "Kg",
            "unit_conversion_ratio": 1.0,
            "average_cost": 50.0,
            "min_stock": 10.0,
        },
        headers=store_hdr,
    )
    assert rm_resp.status_code == 201
    rm_id = rm_resp.json()["id"]

    # Positive adjustment (+25 Kg)
    adj_in = client.post(
        "/api/v1/inventory/adjust",
        json={
            "item_type": "raw_material",
            "item_id": rm_id,
            "adjustment_type": "ADD",
            "quantity": 25.0,
            "reason": "Opening stock count",
        },
        headers=store_hdr,
    )
    assert adj_in.status_code == 201
    assert adj_in.json()["balance_after"] == 25.0

    # Negative adjustment exceeding balance (-40 Kg) must fail
    adj_fail = client.post(
        "/api/v1/inventory/adjust",
        json={
            "item_type": "raw_material",
            "item_id": rm_id,
            "adjustment_type": "DEDUCT",
            "quantity": 40.0,
            "reason": "Invalid deduction",
        },
        headers=store_hdr,
    )
    assert adj_fail.status_code == 400
    assert "Insufficient" in adj_fail.json()["detail"]

    # Check ledger entries
    ledger_resp = client.get("/api/v1/inventory/ledger?item_type=raw_material", headers=store_hdr)
    assert ledger_resp.status_code == 200
    assert len(ledger_resp.json()) == 1
