from dataclasses import dataclass, field

from app.models.telemetry import TelemetryRecord


@dataclass(slots=True)
class ValidationIssue:
    field_name: str
    message: str
    severity: float


@dataclass(slots=True)
class ValidationContext:
    record: TelemetryRecord
    issues: list[ValidationIssue] = field(default_factory=list)


class ValidationPlugin:
    name: str = "base"

    def validate(self, context: ValidationContext) -> None:
        raise NotImplementedError
