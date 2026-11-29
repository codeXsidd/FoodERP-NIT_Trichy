"""Sales Order creation, submission, approval, and role restriction tests."""


def test_sales_order_workflow_and_rbac(client, auth_headers):
    sales_hdr = auth_headers("salesman", "SALESMAN")
    admin_hdr = auth_headers("admin", "ADMIN")
    store_hdr = auth_headers("storekeeper", "STOREKEEPER")

    cust = client.post(
        "/api/v1/customers",
        json={
            "code": "CUST-S1",
            "name": "Lakshmi Store",
            "phone": "9840100001",
            "billing_address": "Trichy",
            "shipping_address": "Trichy",
            "state": "Tamil Nadu",
        },
        headers=sales_hdr,
    ).json()

    prod = client.post(
        "/api/v1/products",
        json={
            "code": "FG-S1",
            "name": "Sambar Powder",
            "unit": "Packet",
            "selling_price": 200.0,
            "hsn_code": "09109100",
            "gst_rate": 5.0,
        },
        headers=store_hdr,
    ).json()

    # Create Sales Order
    so_resp = client.post(
        "/api/v1/sales",
        json={
            "customer_id": cust["id"],
            "delivery_address": "Trichy",
            "items": [
                {
                    "product_id": prod["id"],
                    "quantity": 10.0,
                    "unit_price": 200.0,
                    "discount_pct": 0.0,
                    "tax_rate": 5.0,
                }
            ],
        },
        headers=sales_hdr,
    )
    assert so_resp.status_code == 201
    so = so_resp.json()
    assert so["status"] == "DRAFT"
    assert so["total_amount"] == 2100.0

    # Submit order
    sub_resp = client.post(f"/api/v1/sales/{so['id']}/submit", headers=sales_hdr)
    assert sub_resp.status_code == 200
    assert sub_resp.json()["status"] == "PENDING_APPROVAL"

    # Salesman cannot approve own order -> 403
    sales_approve = client.post(f"/api/v1/sales/{so['id']}/approve", headers=sales_hdr)
    assert sales_approve.status_code == 403

    # Admin approves order
    adm_approve = client.post(f"/api/v1/sales/{so['id']}/approve", headers=admin_hdr)
    assert adm_approve.status_code == 200
    assert adm_approve.json()["status"] == "APPROVED"
