from fastapi.testclient import TestClient
from app.main import app1

client = TestClient(app1)


# test the health check endpoint
def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"application": "ShopAssist AI", "status": "UP"}
