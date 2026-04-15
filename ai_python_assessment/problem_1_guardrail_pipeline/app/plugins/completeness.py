from app.plugins.base import ValidationContext, ValidationIssue, ValidationPlugin


class CompletenessValidationPlugin(ValidationPlugin):
    name = "completeness_validation"

    TRACKED_FIELDS: tuple[str, ...] = (
        "temperature",
        "humidity",
        "pressure",
        "vibration",
        "battery",
    )

    def validate(self, context: ValidationContext) -> None:
        for field_name in self.TRACKED_FIELDS:
            if getattr(context.record, field_name) is None:
                context.issues.append(
                    ValidationIssue(
                        field_name=field_name,
                        message=f"{field_name} missing",
                        severity=0.25,
                    )
                )
