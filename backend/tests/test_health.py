from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_status_code():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200


def test_health_endpoint_json_body():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.json() == {"status": "ok", "service": "FoodERP Backend"}
