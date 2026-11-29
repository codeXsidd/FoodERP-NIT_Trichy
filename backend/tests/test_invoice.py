"""GST Invoice calculation tests (Intra-state CGST+SGST and Inter-state IGST)."""


def _create_approved_order(client, auth_headers, state: str):
    sales_hdr = auth_headers("salesman", "SALESMAN")
    admin_hdr = auth_headers("admin", "ADMIN")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    cust = client.post(
        "/api/v1/customers",
        json={
            "code": f"CUST-{state[:2].upper()}",
            "name": f"Customer {state}",
            "phone": "9840100001",
            "billing_address": state,
            "shipping_address": state,
            "state": state,
            "gstin": "33AAA1111A1Z1" if state == "Tamil Nadu" else "29AAA2222B1Z2",
        },
        headers=sales_hdr,
    ).json()

    prod = client.post(
        "/api/v1/products",
        json={
            "code": f"FG-{state[:2].upper()}",
            "name": "Murukku 1kg",
            "unit": "Packet",
            "selling_price": 100.0,
            "hsn_code": "21069099",
            "gst_rate": 12.0,
        },
        headers=store_hdr,
    ).json()

    so = client.post(
        "/api/v1/sales",
        json={
            "customer_id": cust["id"],
            "delivery_address": state,
            "items": [{"product_id": prod["id"], "quantity": 10.0, "unit_price": 100.0, "discount_pct": 0.0, "tax_rate": 12.0}],
        },
        headers=sales_hdr,
    ).json()

    client.post(f"/api/v1/sales/{so['id']}/approve", headers=admin_hdr)
    return so, cust


def test_gst_invoice_intrastate_cgst_sgst(client, auth_headers):
    acc_hdr = auth_headers("accountant", "ACCOUNTANT")
    so, cust = _create_approved_order(client, auth_headers, "Tamil Nadu")

    inv_resp = client.post("/api/v1/invoices/generate", json={"sales_order_id": so["id"]}, headers=acc_hdr)
    assert inv_resp.status_code == 201
    inv = inv_resp.json()
    assert inv["is_interstate"] is False
    assert inv["taxable_amount"] == 1000.0
    assert inv["cgst_amount"] == 60.0
    assert inv["sgst_amount"] == 60.0
    assert inv["igst_amount"] == 0.0
    assert inv["total_amount"] == 1120.0
    assert inv["outstanding_amount"] == 1120.0


def test_gst_invoice_interstate_igst(client, auth_headers):
    acc_hdr = auth_headers("accountant", "ACCOUNTANT")
    so, cust = _create_approved_order(client, auth_headers, "Karnataka")

    inv_resp = client.post("/api/v1/invoices/generate", json={"sales_order_id": so["id"]}, headers=acc_hdr)
    assert inv_resp.status_code == 201
    inv = inv_resp.json()
    assert inv["is_interstate"] is True
    assert inv["taxable_amount"] == 1000.0
    assert inv["cgst_amount"] == 0.0
    assert inv["sgst_amount"] == 0.0
    assert inv["igst_amount"] == 120.0
    assert inv["total_amount"] == 1120.0
