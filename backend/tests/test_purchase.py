"""Purchase Order & Goods Receipt Note (GRN) tests."""


def test_purchase_order_approve_and_grn_stock_posting(client, auth_headers):
    admin_hdr = auth_headers("admin", "ADMIN")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    # 1. Create Supplier & Raw Material
    sup = client.post(
        "/api/v1/suppliers",
        json={
            "code": "SUP-T1",
            "name": "Cauvery Mills",
            "phone": "9842100001",
            "address": "Thanjavur, TN",
        },
        headers=store_hdr,
    ).json()

    rm = client.post(
        "/api/v1/raw-materials",
        json={
            "code": "RM-PO1",
            "name": "Gram Flour",
            "category": "Flour",
            "purchase_unit": "Kg",
            "base_unit": "Kg",
            "unit_conversion_ratio": 1.0,
            "average_cost": 80.0,
            "min_stock": 10.0,
        },
        headers=store_hdr,
    ).json()

    # 2. Create PO
    po_resp = client.post(
        "/api/v1/purchases",
        json={
            "supplier_id": sup["id"],
            "items": [
                {
                    "item_type": "raw_material",
                    "raw_material_id": rm["id"],
                    "item_name": rm["name"],
                    "quantity": 50.0,
                    "unit": "Kg",
                    "unit_price": 80.0,
                    "tax_rate": 5.0,
                }
            ],
        },
        headers=store_hdr,
    )
    assert po_resp.status_code == 201
    po = po_resp.json()
    assert po["status"] == "DRAFT"
    po_item_id = po["items"][0]["id"]

    # 3. GRN before approval must fail
    grn_fail = client.post(
        "/api/v1/purchases/grn",
        json={
            "po_id": po["id"],
            "items": [
                {
                    "po_item_id": po_item_id,
                    "received_qty": 50.0,
                    "accepted_qty": 50.0,
                    "rejected_qty": 0.0,
                }
            ],
        },
        headers=store_hdr,
    )
    assert grn_fail.status_code == 400

    # 4. Approve PO (Admin)
    app_resp = client.post(f"/api/v1/purchases/{po['id']}/approve", headers=admin_hdr)
    assert app_resp.status_code == 200
    assert app_resp.json()["status"] == "APPROVED"

    # 5. Receive Goods (GRN) -> Stock increases by 50
    grn_resp = client.post(
        "/api/v1/purchases/grn",
        json={
            "po_id": po["id"],
            "supplier_invoice_no": "INV-S1",
            "items": [
                {
                    "po_item_id": po_item_id,
                    "received_qty": 50.0,
                    "accepted_qty": 50.0,
                    "rejected_qty": 0.0,
                }
            ],
        },
        headers=store_hdr,
    )
    assert grn_resp.status_code == 201
    assert grn_resp.json()["total_accepted_value"] == 4000.0

    # Verify raw material stock updated
    rm_after = client.get(f"/api/v1/raw-materials/{rm['id']}", headers=store_hdr).json()
    assert rm_after["current_stock"] == 50.0

    # 6. Duplicate GRN on RECEIVED PO must fail
    dup_grn = client.post(
        "/api/v1/purchases/grn",
        json={
            "po_id": po["id"],
            "items": [
                {
                    "po_item_id": po_item_id,
                    "received_qty": 50.0,
                    "accepted_qty": 50.0,
                    "rejected_qty": 0.0,
                }
            ],
        },
        headers=store_hdr,
    )
    assert dup_grn.status_code == 400
