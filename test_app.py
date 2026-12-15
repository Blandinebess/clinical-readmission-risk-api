from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_read_root():
    """Verify root/health endpoint responds cleanly."""
    response = client.get("/")
    assert response.status_code == 200


def test_predict_readmission_valid():
    """Verify valid patient payload returns a valid risk prediction."""
    payload = {
        "age": 120,
        "bmi": 10.0,
        "systolic_bp": 70,
        "num_previous_admissions": 0,
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "risk_level" in data
    assert data["risk_level"] in {"HIGH RISK OF READMISSION", "LOW/MODERATE RISK"}
    assert "readmission_probability_pct" in data
    assert 0 <= data["readmission_probability_pct"] <= 100


def test_predict_readmission_invalid_payload():
    """Verify incomplete or invalid payload is rejected."""
    response = client.post("/predict", json={"age": "not-a-number"})
    assert response.status_code in {400, 422}
    data = response.json()
    assert "detail" in data

    