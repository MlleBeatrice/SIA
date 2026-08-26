"""
Knowledge Engine — Exceptions.

Clear, actionable error messages for knowledge extraction issues.
"""


class KnowledgeEngineError(Exception):
    """Base exception for Knowledge Engine errors."""
    pass


class KnowledgeValidationError(KnowledgeEngineError):
    """Raised when the KnowledgeBase output fails validation."""

    def __init__(self, message: str, errors: list = None):
        super().__init__(message)
        self.errors = errors or []


class FormulaValidationError(KnowledgeEngineError):
    """Raised when a formula has been modified or is inconsistent with the source."""

    def __init__(self, formula_id: str, expected: str, actual: str):
        self.formula_id = formula_id
        self.expected = expected
        self.actual = actual
        super().__init__(
            f"Formula '{formula_id}' was modified. "
            f"Expected: '{expected}', Got: '{actual}'"
        )
