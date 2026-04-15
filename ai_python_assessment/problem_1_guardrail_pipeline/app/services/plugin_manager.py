from app.plugins.base import ValidationContext, ValidationPlugin
from app.plugins.completeness import CompletenessValidationPlugin
from app.plugins.range_checks import RangeValidationPlugin


class PluginManager:
    def __init__(self) -> None:
        self._plugins: list[ValidationPlugin] = [
            CompletenessValidationPlugin(),
            RangeValidationPlugin(),
        ]

    def run(self, context: ValidationContext) -> ValidationContext:
        for plugin in self._plugins:
            plugin.validate(context)
        return context
