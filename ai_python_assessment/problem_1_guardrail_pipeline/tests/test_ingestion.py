from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthcheck() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ingest_payload_returns_confidence() -> None:
    payload = {
        "records": [
            {
                "device_id": "sensor-a",
                "timestamp": "2026-04-15T12:00:00Z",
                "temperature": 21.5,
                "humidity": 45.0,
                "pressure": 1008.0,
                "vibration": 0.2,
                "battery": 80.0,
            }
        ]
    }
    response = client.post("/ingest", json=payload)
    assert response.status_code == 202
    body = response.json()
    assert "overall_confidence" in body
    assert body["results"][0]["field_audits"][0]["field_name"] == "temperature"
