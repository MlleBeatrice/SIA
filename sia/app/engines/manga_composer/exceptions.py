"""
Manga Composer — Exceptions.
"""


class ComposerError(Exception):
    """Base exception for Manga Composer."""
    pass


class ComposerValidationError(ComposerError):
    """Raised when input validation fails."""

    def __init__(self, message: str, errors: list = None):
        super().__init__(message)
        self.errors = errors or []


class RenderingError(ComposerError):
    """Raised when rendering a page element fails."""

    def __init__(self, message: str, page_number: int = None, panel_id: str = None):
        self.page_number = page_number
        self.panel_id = panel_id
        super().__init__(message)
