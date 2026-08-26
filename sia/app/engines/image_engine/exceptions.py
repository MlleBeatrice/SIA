"""
Image Engine — Exceptions.
"""


class ImageEngineError(Exception):
    """Base exception for Image Engine errors."""
    pass


class ImageValidationError(ImageEngineError):
    """Raised when an image asset fails validation."""

    def __init__(self, message: str, panel_id: str = None, errors: list = None):
        self.panel_id = panel_id
        self.errors = errors or []
        super().__init__(message)


class ImageGenerationError(ImageEngineError):
    """Raised when image generation fails after retries."""

    def __init__(self, message: str, panel_id: str = None, retries: int = 0):
        self.panel_id = panel_id
        self.retries = retries
        super().__init__(message)
