"""
Storyboard Engine — Exceptions.
"""


class StoryboardEngineError(Exception):
    """Base exception for Storyboard Engine errors."""
    pass


class StoryboardValidationError(StoryboardEngineError):
    """Raised when the Storyboard fails validation."""

    def __init__(self, message: str, errors: list = None):
        super().__init__(message)
        self.errors = errors or []
