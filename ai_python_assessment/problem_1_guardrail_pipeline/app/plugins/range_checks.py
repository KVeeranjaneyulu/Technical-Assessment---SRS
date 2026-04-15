from app.plugins.base import ValidationContext, ValidationIssue, ValidationPlugin


class RangeValidationPlugin(ValidationPlugin):
    name = "range_validation"

    VALID_RANGES: dict[str, tuple[float, float]] = {
        "temperature": (-40.0, 125.0),
        "humidity": (0.0, 100.0),
        "pressure": (850.0, 1150.0),
        "vibration": (0.0, 5.0),
        "battery": (0.0, 100.0),
    }

    def validate(self, context: ValidationContext) -> None:
        for field_name, (lower, upper) in self.VALID_RANGES.items():
            value = getattr(context.record, field_name)
            if value is None:
                continue
            if not lower <= value <= upper:
                context.issues.append(
                    ValidationIssue(
                        field_name=field_name,
                        message=f"{field_name} out of range [{lower}, {upper}]",
                        severity=0.45,
                    )
                )
