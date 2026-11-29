"""Customer Master Data CRUD tests."""


def test_customer_crud_lifecycle(client, auth_headers):
    admin_hdr = auth_headers("admin", "ADMIN")
    sales_hdr = auth_headers("salesman", "SALESMAN")

    # Create customer as salesman
    payload = {
        "code": "CUST-T1",
        "name": "Trichy Mart",
        "contact_person": "Ravi",
        "phone": "9876543210",
        "email": "ravi@trichymart.in",
        "billing_address": "10 Main Road, Trichy",
        "shipping_address": "10 Main Road, Trichy",
        "gstin": "33AABCT1234A1Z5",
        "state": "Tamil Nadu",
        "credit_limit": 50000.0,
        "opening_balance": 0.0,
    }
    resp = client.post("/api/v1/customers", json=payload, headers=sales_hdr)
    assert resp.status_code == 201
    cust = resp.json()
    assert cust["code"] == "CUST-T1"
    cust_id = cust["id"]

    # List customers
    list_resp = client.get("/api/v1/customers", headers=sales_hdr)
    assert list_resp.status_code == 200
    assert any(c["id"] == cust_id for c in list_resp.json())

    # Get single customer
    get_resp = client.get(f"/api/v1/customers/{cust_id}", headers=sales_hdr)
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Trichy Mart"

    # Update customer
    upd_resp = client.put(
        f"/api/v1/customers/{cust_id}",
        json={"credit_limit": 75000.0},
        headers=admin_hdr,
    )
    assert upd_resp.status_code == 200
    assert upd_resp.json()["credit_limit"] == 75000.0
