# Problem 1 - Self-Healing AI Ingestion Pipeline

An asynchronous FastAPI service that validates, detects anomalies, heals telemetry, and routes low-confidence batches to a review queue.

## Features

- async ingestion endpoint
- strict Pydantic schema validation
- modular validation plugin architecture
- anomaly detection using rolling z-score statistics
- healing for missing/garbage values using simple regression over recent history
- batch confidence scoring
- review queue persisted to SQLite when confidence < 0.7

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Example Request

```bash
curl -X POST http://127.0.0.1:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "records": [
      {
        "device_id": "sensor-1",
        "timestamp": "2026-04-15T12:00:00Z",
        "temperature": 25.0,
        "humidity": 45.0,
        "pressure": 1012.0,
        "vibration": 0.12,
        "battery": 91.0
      }
    ]
  }'
```

## Design Notes

- validation rules are plugins so new rules can be introduced without changing core ingestion logic
- anomaly detection uses per-device historical stats stored in memory for prototype simplicity
- healing uses lightweight linear regression when sufficient history exists, otherwise median fallback
- low-confidence payloads are routed to a review queue table for later inspection

