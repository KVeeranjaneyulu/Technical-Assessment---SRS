# Problem 2 - RAG Evaluation & Observability Tool

A local, open-source RAG pipeline with automated scoring and a self-correction loop.

## Features

- folder-based ingestion of `.txt` files
- recursive chunking with overlap
- local vector index using FAISS
- open-source embeddings using `sentence-transformers`
- self-checking Q&A workflow
- RAG triad scoring:
  - context relevance
  - faithfulness
  - answer relevance
- automatic self-correction when faithfulness falls below threshold

## Run CLI

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main --data-dir data/sample_docs --question "What is the SLA for anomaly review?"
```

## Run API

```bash
uvicorn app.api.main:app --reload --port 8001
```

## Example API Request

```bash
curl -X POST http://127.0.0.1:8001/ask \
  -H "Content-Type: application/json" \
  -d '{
    "data_dir": "data/sample_docs",
    "question": "How should customer PII be handled?",
    "top_k": 3
  }'
```

## Design Notes

- For prototype simplicity and open-source portability, generation is extractive-abstractive-lite: the system synthesizes from retrieved chunks without relying on paid APIs.
- The evaluation loop is deterministic and auditable, which is useful in interviews because every score can be explained.
- If you want stronger generation quality later, the `AnswerGenerator` interface can be replaced with a hosted or local instruction-tuned model.

