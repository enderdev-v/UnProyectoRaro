from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Meta competitivo de Pokemon" in response.text

def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "pokemon_predictions_total" in response.text
