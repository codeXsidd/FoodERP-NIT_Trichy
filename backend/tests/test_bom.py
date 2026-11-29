"""Bill of Materials (BOM) & Versioning tests."""


def test_bom_create_versioning_and_standard_cost(client, auth_headers):
    prod_hdr = auth_headers("production", "PRODUCTION_MANAGER")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    prod = client.post(
        "/api/v1/products",
        json={
            "code": "FG-B1",
            "name": "Murukku 1kg",
            "unit": "Packet",
            "selling_price": 240.0,
            "hsn_code": "21069099",
            "gst_rate": 12.0,
        },
        headers=store_hdr,
    ).json()

    rm = client.post(
        "/api/v1/raw-materials",
        json={
            "code": "RM-B1",
            "name": "Rice Flour",
            "category": "Flour",
            "purchase_unit": "Kg",
            "base_unit": "Kg",
            "unit_conversion_ratio": 1.0,
            "average_cost": 50.0,
            "min_stock": 10.0,
        },
        headers=store_hdr,
    ).json()

    # Create v1.0 active BOM
    b1 = client.post(
        "/api/v1/boms",
        json={
            "product_id": prod["id"],
            "version": "v1.0",
            "expected_yield": 10.0,
            "standard_wastage_pct": 0.0,
            "is_active": True,
            "items": [
                {
                    "item_type": "raw_material",
                    "raw_material_id": rm["id"],
                    "quantity": 10.0,
                    "unit": "Kg",
                }
            ],
        },
        headers=prod_hdr,
    )
    assert b1.status_code == 201
    b1_data = b1.json()
    # 10 Kg * 50 = 500 / 10 yield = 50.0 per unit
    assert b1_data["standard_cost"] == 50.0
    assert b1_data["is_active"] is True

    # Create v2.0 active BOM -> v1.0 must auto-retire
    b2 = client.post(
        "/api/v1/boms",
        json={
            "product_id": prod["id"],
            "version": "v2.0",
            "expected_yield": 10.0,
            "standard_wastage_pct": 10.0,
            "is_active": True,
            "items": [
                {
                    "item_type": "raw_material",
                    "raw_material_id": rm["id"],
                    "quantity": 10.0,
                    "unit": "Kg",
                }
            ],
        },
        headers=prod_hdr,
    )
    assert b2.status_code == 201
    assert b2.json()["standard_cost"] == 55.0

    # Verify v1.0 is now inactive
    b1_check = client.get(f"/api/v1/boms/{b1_data['id']}", headers=prod_hdr).json()
    assert b1_check["is_active"] is False
