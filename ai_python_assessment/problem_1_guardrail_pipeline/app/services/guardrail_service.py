from collections import defaultdict
from uuid import uuid4

from app.core.config import settings
from app.models.telemetry import FieldAudit, IngestionRequest, IngestionResponse, RecordResult
from app.plugins.base import ValidationContext
from app.services.anomaly_detector import AnomalyDetector
from app.services.history_store import HistoryStore
from app.services.imputer import TelemetryImputer
from app.services.plugin_manager import PluginManager
from app.storage.review_queue import ReviewQueueRepository


class GuardrailService:
    TRACKED_FIELDS: tuple[str, ...] = (
        "temperature",
        "humidity",
        "pressure",
        "vibration",
        "battery",
    )

    def __init__(self) -> None:
        self.plugin_manager = PluginManager()
        self.history_store = HistoryStore()
        self.anomaly_detector = AnomalyDetector(self.history_store)
        self.imputer = TelemetryImputer(self.history_store)
        self.review_queue = ReviewQueueRepository()

    async def process_batch(self, payload: IngestionRequest) -> IngestionResponse:
        batch_id = str(uuid4())
        record_results: list[RecordResult] = []

        for record in payload.records:
            validation_context = self.plugin_manager.run(ValidationContext(record=record))
            grouped_issues: dict[str, list[str]] = defaultdict(list)
            for issue in validation_context.issues:
                grouped_issues[issue.field_name].append(issue.message)

            field_audits: list[FieldAudit] = []
            record_confidences: list[float] = []

            for field_name in self.TRACKED_FIELDS:
                original_value = getattr(record, field_name)
                reasons = list(grouped_issues.get(field_name, []))

                anomaly = self.anomaly_detector.evaluate(record.device_id, field_name, original_value)
                if anomaly.is_anomaly and anomaly.reason:
                    reasons.append(anomaly.reason)

                needs_healing = original_value is None or anomaly.is_anomaly or bool(grouped_issues.get(field_name))
                final_value = original_value
                status = "accepted"
                confidence = 0.95

                if needs_healing:
                    healed = self.imputer.heal(record.device_id, field_name)
                    final_value = healed.value
                    status = "flagged" if healed.value is None else "imputed"
                    confidence = healed.confidence if healed.value is not None else 0.3
                    reasons.append(f"healing_method={healed.method}")
                elif anomaly.score > 0:
                    confidence = max(0.5, 1.0 - anomaly.score)

                field_audits.append(
                    FieldAudit(
                        field_name=field_name,
                        original_value=original_value,
                        final_value=final_value,
                        status=status,
                        reasons=reasons,
                        confidence=round(confidence, 3),
                    )
                )
                record_confidences.append(confidence)
                if final_value is not None:
                    setattr(record, field_name, final_value)

            self.history_store.append_record(record)
            record_results.append(
                RecordResult(
                    device_id=record.device_id,
                    timestamp=record.timestamp,
                    field_audits=field_audits,
                    record_confidence=round(sum(record_confidences) / len(record_confidences), 3),
                )
            )

        overall_confidence = round(
            sum(result.record_confidence for result in record_results) / len(record_results),
            3,
        )
        routed_to_review = overall_confidence < settings.low_confidence_threshold
        review_reason = None

        response = IngestionResponse(
            batch_id=batch_id,
            overall_confidence=overall_confidence,
            routed_to_review=routed_to_review,
            review_reason=review_reason,
            results=record_results,
        )

        if routed_to_review:
            review_reason = (
                f"batch confidence {overall_confidence:.3f} below threshold "
                f"{settings.low_confidence_threshold:.2f}"
            )
            response.review_reason = review_reason
            await self.review_queue.enqueue(
                batch_id=batch_id,
                reason=review_reason,
                confidence=overall_confidence,
                payload=payload.model_dump(mode="json"),
            )

        return response
