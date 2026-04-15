from dataclasses import dataclass

from app.services.history_store import HistoryStore


@dataclass(slots=True)
class ImputationResult:
    value: float | None
    confidence: float
    method: str


class TelemetryImputer:
    def __init__(self, history_store: HistoryStore) -> None:
        self.history_store = history_store

    def heal(self, device_id: str, field_name: str) -> ImputationResult:
        regression_prediction = self.history_store.fit_regression_prediction(device_id, field_name)
        if regression_prediction is not None:
            return ImputationResult(
                value=round(regression_prediction, 3),
                confidence=0.82,
                method="linear_regression",
            )

        median_value = self.history_store.get_median(device_id, field_name)
        if median_value is not None:
            return ImputationResult(
                value=round(median_value, 3),
                confidence=0.68,
                method="median_fallback",
            )

        return ImputationResult(value=None, confidence=0.3, method="no_history")
