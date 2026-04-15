from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class TelemetryRecord(BaseModel):
    device_id: str = Field(min_length=1)
    timestamp: datetime
    temperature: float | None = None
    humidity: float | None = None
    pressure: float | None = None
    vibration: float | None = None
    battery: float | None = None

    @field_validator("device_id")
    @classmethod
    def normalize_device_id(cls, value: str) -> str:
        return value.strip()


class IngestionRequest(BaseModel):
    records: list[TelemetryRecord] = Field(min_length=1)


class FieldAudit(BaseModel):
    field_name: str
    original_value: float | None
    final_value: float | None
    status: Literal["accepted", "imputed", "flagged"]
    reasons: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)


class RecordResult(BaseModel):
    device_id: str
    timestamp: datetime
    field_audits: list[FieldAudit]
    record_confidence: float = Field(ge=0.0, le=1.0)


class IngestionResponse(BaseModel):
    batch_id: str
    overall_confidence: float = Field(ge=0.0, le=1.0)
    routed_to_review: bool
    review_reason: str | None = None
    results: list[RecordResult]
