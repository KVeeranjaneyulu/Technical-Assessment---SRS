from fastapi import APIRouter, status

from app.models.telemetry import IngestionRequest, IngestionResponse
from app.services.guardrail_service import GuardrailService

router = APIRouter()
service = GuardrailService()


@router.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post(
    "/ingest",
    response_model=IngestionResponse,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["ingestion"],
)
async def ingest_payload(payload: IngestionRequest) -> IngestionResponse:
    return await service.process_batch(payload)
