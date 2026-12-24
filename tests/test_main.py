from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# test the health check endpoint
def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"application": "ShopAssist AI", "status": "UP"}

# test the chat endpoint
def test_chat():
    response = client.post("/chat", json={"message": "What is the return policy?"})
    assert response.status_code == 200
    assert "answer" in response.json()
