"""Payment collection, invoice allocation, and customer outstanding update tests."""


def test_payment_allocation_and_outstanding_balance(client, auth_headers):
    sales_hdr = auth_headers("salesman", "SALESMAN")
    admin_hdr = auth_headers("admin", "ADMIN")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")
    acc_hdr = auth_headers("accountant", "ACCOUNTANT")

    cust = client.post(
        "/api/v1/customers",
        json={"code": "CUST-PAY", "name": "Pay Mart", "phone": "9840100088", "billing_address": "TN", "state": "Tamil Nadu"},
        headers=sales_hdr,
    ).json()

    prod = client.post(
        "/api/v1/products",
        json={"code": "FG-PAY", "name": "Rasam Powder", "unit": "Packet", "selling_price": 100.0, "gst_rate": 5.0},
        headers=store_hdr,
    ).json()

    so = client.post(
        "/api/v1/sales",
        json={
            "customer_id": cust["id"],
            "delivery_address": "TN",
            "items": [{"product_id": prod["id"], "quantity": 10.0, "unit_price": 100.0, "discount_pct": 0.0, "tax_rate": 5.0}],
        },
        headers=sales_hdr,
    ).json()
    client.post(f"/api/v1/sales/{so['id']}/approve", headers=admin_hdr)

    inv = client.post("/api/v1/invoices/generate", json={"sales_order_id": so["id"]}, headers=acc_hdr).json()
    assert inv["total_amount"] == 1050.0

    # Partial payment of 500
    p1 = client.post(
        "/api/v1/payments",
        json={
            "payment_type": "CUSTOMER_RECEIPT",
            "entity_id": cust["id"],
            "invoice_id": inv["id"],
            "amount": 500.0,
            "payment_mode": "UPI",
            "reference_no": "UPI-101",
        },
        headers=acc_hdr,
    )
    assert p1.status_code == 201

    inv_mid = client.get(f"/api/v1/invoices/{inv['id']}", headers=acc_hdr).json()
    assert inv_mid["status"] == "PARTIALLY_PAID"
    assert inv_mid["outstanding_amount"] == 550.0

    # Remaining payment of 550
    p2 = client.post(
        "/api/v1/payments",
        json={
            "payment_type": "CUSTOMER_RECEIPT",
            "entity_id": cust["id"],
            "invoice_id": inv["id"],
            "amount": 550.0,
            "payment_mode": "NEFT",
            "reference_no": "NEFT-202",
        },
        headers=acc_hdr,
    )
    assert p2.status_code == 201

    inv_paid = client.get(f"/api/v1/invoices/{inv['id']}", headers=acc_hdr).json()
    assert inv_paid["status"] == "PAID"
    assert inv_paid["outstanding_amount"] == 0.0

    cust_after = client.get(f"/api/v1/customers/{cust['id']}", headers=acc_hdr).json()
    assert cust_after["current_balance"] == 0.0
