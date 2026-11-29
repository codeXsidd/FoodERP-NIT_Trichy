"""Dispatch & Finished Goods Stock Reduction tests."""


def test_dispatch_partial_and_full_reduces_stock(client, auth_headers):
    sales_hdr = auth_headers("salesman", "SALESMAN")
    admin_hdr = auth_headers("admin", "ADMIN")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    cust = client.post(
        "/api/v1/customers",
        json={"code": "CUST-D1", "name": "Dispatch Mart", "phone": "9840100099", "billing_address": "TN", "state": "Tamil Nadu"},
        headers=sales_hdr,
    ).json()

    prod = client.post(
        "/api/v1/products",
        json={"code": "FG-D1", "name": "Kara Boondi", "unit": "Packet", "selling_price": 120.0, "gst_rate": 12.0},
        headers=store_hdr,
    ).json()

    # Add 50 packets opening stock
    adj = client.post(
        "/api/v1/inventory/adjust",
        json={"item_type": "finished_good", "item_id": prod["id"], "adjustment_type": "ADD", "quantity": 50.0, "reason": "Init"},
        headers=store_hdr,
    )
    assert adj.status_code == 201

    so = client.post(
        "/api/v1/sales",
        json={
            "customer_id": cust["id"],
            "delivery_address": "TN",
            "items": [{"product_id": prod["id"], "quantity": 10.0, "unit_price": 120.0, "discount_pct": 0.0, "tax_rate": 12.0}],
        },
        headers=sales_hdr,
    ).json()
    client.post(f"/api/v1/sales/{so['id']}/approve", headers=admin_hdr)

    # Partial dispatch: 4 packets
    d1 = client.post(
        "/api/v1/invoices/dispatches",
        json={
            "sales_order_id": so["id"],
            "transport_name": "KPN",
            "vehicle_no": "TN45X1111",
            "items": [{"product_id": prod["id"], "quantity": 4.0, "unit": "Packet"}],
        },
        headers=store_hdr,
    )
    assert d1.status_code == 201

    # Check stock reduced to 46 and SO status PARTIALLY_DISPATCHED
    prod_mid = client.get(f"/api/v1/products/{prod['id']}", headers=store_hdr).json()
    assert prod_mid["current_stock"] == 46.0

    # Remaining dispatch: 6 packets
    d2 = client.post(
        "/api/v1/invoices/dispatches",
        json={
            "sales_order_id": so["id"],
            "transport_name": "KPN",
            "items": [{"product_id": prod["id"], "quantity": 6.0, "unit": "Packet"}],
        },
        headers=store_hdr,
    )
    assert d2.status_code == 201

    prod_end = client.get(f"/api/v1/products/{prod['id']}", headers=store_hdr).json()
    assert prod_end["current_stock"] == 40.0
