# AI Python Assessment Submission

This repository contains two complete, open-source solutions for the technical assessment:

1. **Problem 1 - Self-Healing AI Ingestion Pipeline**
2. **Problem 2 - RAG Evaluation & Observability Tool**

These projects are implemented with production-oriented structure, type hints, tests, sample data, and optional Docker support.

## Why these two problems?

This pairing gives strong coverage across:
- async Python services
- schema validation and plugin-based design
- anomaly detection and data healing
- retrieval-augmented generation pipelines
- automated RAG evaluation and self-correction

## Repository Layout

```text
ai_python_assessment/
├── README.md
├── problem_1_guardrail_pipeline/
└── problem_2_rag_eval/
```

## Requirements

- Python 3.11+
- `pip install -r requirements.txt` inside each problem folder

## Running Problem 1

```bash
cd problem_1_guardrail_pipeline
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI:
- `http://127.0.0.1:8000/docs`

## Running Problem 2

```bash
cd problem_2_rag_eval
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main --data-dir data/sample_docs --question "How should customer PII be handled?"
```

Optional FastAPI service:

```bash
uvicorn app.api.main:app --reload --port 8001
```

## Tests

### Problem 1
```bash
cd problem_1_guardrail_pipeline
pytest -q
```

### Problem 2
```bash
cd problem_2_rag_eval
pytest -q
```

## Docker

Each problem includes a `Dockerfile`. A root `docker-compose.yml` is also included for convenience.

```bash
docker compose up --build
```



