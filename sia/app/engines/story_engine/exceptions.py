"""
Story Engine — Exceptions.
"""


class StoryEngineError(Exception):
    """Base exception for Story Engine errors."""
    pass


class ScenarioValidationError(StoryEngineError):
    """Raised when the generated Scenario fails validation."""

    def __init__(self, message: str, errors: list = None):
        super().__init__(message)
        self.errors = errors or []


class CoverageError(StoryEngineError):
    """Raised when critical/high knowledge elements are not covered."""

    def __init__(self, missing_ids: list):
        self.missing_ids = missing_ids
        super().__init__(
            f"{len(missing_ids)} critical/high element(s) not covered: {missing_ids}"
        )
