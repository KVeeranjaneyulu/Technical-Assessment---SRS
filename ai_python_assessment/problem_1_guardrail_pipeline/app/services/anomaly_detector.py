from dataclasses import dataclass
from statistics import mean, pstdev

from app.core.config import settings
from app.services.history_store import HistoryStore


@dataclass(slots=True)
class AnomalyResult:
    is_anomaly: bool
    score: float
    reason: str | None


class AnomalyDetector:
    def __init__(self, history_store: HistoryStore) -> None:
        self.history_store = history_store

    def evaluate(self, device_id: str, field_name: str, value: float | None) -> AnomalyResult:
        if value is None:
            return AnomalyResult(is_anomaly=False, score=0.0, reason=None)

        history = self.history_store.get_values(device_id, field_name)
        if len(history) < settings.minimum_history_for_detection:
            return AnomalyResult(is_anomaly=False, score=0.0, reason=None)

        std_dev = pstdev(history)
        if std_dev == 0:
            return AnomalyResult(is_anomaly=False, score=0.0, reason=None)

        z_score = abs((value - mean(history)) / std_dev)
        is_anomaly = z_score > settings.anomaly_z_threshold
        reason = f"z-score={z_score:.2f}" if is_anomaly else None
        return AnomalyResult(is_anomaly=is_anomaly, score=min(z_score / 5.0, 1.0), reason=reason)
