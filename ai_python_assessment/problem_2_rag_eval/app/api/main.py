from fastapi import FastAPI

from app.core.models import AskRequest, AskResponse
from app.core.pipeline import RagEvaluationPipeline

app = FastAPI(title="RAG Evaluation & Observability Tool", version="1.0.0")
pipeline = RagEvaluationPipeline()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest) -> AskResponse:
    return pipeline.ask(data_dir=request.data_dir, question=request.question, top_k=request.top_k)
