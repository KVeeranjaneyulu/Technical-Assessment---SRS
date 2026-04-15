from collections import defaultdict
from statistics import median

import numpy as np

from app.models.telemetry import TelemetryRecord


class HistoryStore:
    def __init__(self, max_points: int = 200) -> None:
        self.max_points = max_points
        self._store: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))

    def append_record(self, record: TelemetryRecord) -> None:
        for field_name in ("temperature", "humidity", "pressure", "vibration", "battery"):
            value = getattr(record, field_name)
            if value is None:
                continue
            values = self._store[record.device_id][field_name]
            values.append(float(value))
            if len(values) > self.max_points:
                values.pop(0)

    def get_values(self, device_id: str, field_name: str) -> list[float]:
        return list(self._store[device_id][field_name])

    def get_median(self, device_id: str, field_name: str) -> float | None:
        values = self.get_values(device_id, field_name)
        if not values:
            return None
        return float(median(values))

    def fit_regression_prediction(self, device_id: str, field_name: str) -> float | None:
        values = self.get_values(device_id, field_name)
        if len(values) < 3:
            return None
        x = np.arange(len(values), dtype=float)
        y = np.asarray(values, dtype=float)
        slope, intercept = np.polyfit(x, y, deg=1)
        prediction = slope * len(values) + intercept
        return float(prediction)
