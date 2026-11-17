from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
SAMPLE = {
    "name": "Garchomp", "type1": "Dragon", "type2": "Ground",
    "hp": 108, "attack": 130, "defense": 95, "sp_atk": 80,
    "sp_def": 85, "speed": 102, "generation": 4, "legendary": False
}

def test_predict():
    response = client.post("/predict", json=SAMPLE)
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] in (0, 1)
    assert isinstance(body["is_meta"], bool)
    assert 0 <= body["meta_probability"] <= 1
    assert body["pokemon"] == "Garchomp"

def test_invalid_input():
    response = client.post("/predict", json={**SAMPLE, "speed": 0})
    assert response.status_code == 422
