"""Authentication and RBAC tests."""


def test_login_success(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["token_type"] == "bearer"
    assert data["username"] == "admin"
    assert data["role"] == "ADMIN"
    assert "access_token" in data


def test_login_invalid_password(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401


def test_me_requires_auth(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_with_valid_token(client, auth_headers):
    headers = auth_headers("salesman", "SALESMAN")
    resp = client.get("/api/v1/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["username"] == "salesman"
    assert resp.json()["role"] == "SALESMAN"


def test_admin_only_user_list_blocks_salesman(client, auth_headers):
    headers = auth_headers("salesman", "SALESMAN")
    resp = client.get("/api/v1/auth/users", headers=headers)
    assert resp.status_code == 403


def test_owner_can_read_audit_logs(client, auth_headers):
    headers = auth_headers("owner", "OWNER")
    response = client.get("/api/v1/audit", headers=headers)
    assert response.status_code == 200


def test_owner_cannot_manage_users(client, auth_headers):
    headers = auth_headers("owner", "OWNER")
    response = client.get("/api/v1/auth/users", headers=headers)
    assert response.status_code == 403


def test_owner_cannot_perform_storekeeper_write(client, auth_headers):
    headers = auth_headers("owner", "OWNER")
    response = client.post(
        "/api/v1/suppliers",
        headers=headers,
        json={
            "code": "SUP-OWNER-TEST",
            "name": "Owner Must Not Create Supplier",
            "phone": "9000000000",
            "address": "Test address",
        },
    )
    assert response.status_code == 403


def test_owner_can_read_dashboard_and_reports(client, auth_headers):
    headers = auth_headers("owner", "OWNER")
    assert client.get("/api/v1/dashboard/metrics", headers=headers).status_code == 200
    assert client.get("/api/v1/reports/gst-summary", headers=headers).status_code == 200


def test_owner_cannot_read_operational_module_data(client, auth_headers):
    headers = auth_headers("owner", "OWNER")
    assert client.get("/api/v1/customers", headers=headers).status_code == 403
    assert client.get("/api/v1/inventory/ledger", headers=headers).status_code == 403


def test_accountant_can_read_audit_logs(client, auth_headers):
    headers = auth_headers("accountant", "ACCOUNTANT")
    response = client.get("/api/v1/audit", headers=headers)
    assert response.status_code == 200
