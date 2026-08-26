"""
PDF Processor — Exceptions.

Clear, actionable error messages for PDF processing issues.
"""


class PDFProcessorError(Exception):
    """Base exception for PDF Processor errors."""
    pass


class FileNotFoundError_(PDFProcessorError):
    """Raised when the specified PDF file does not exist."""
    pass


class InvalidFileError(PDFProcessorError):
    """Raised when the file is not a valid PDF or cannot be opened."""
    pass


class EmptyDocumentError(PDFProcessorError):
    """Raised when the PDF contains no pages."""
    pass


class ExtractionError(PDFProcessorError):
    """Raised when content extraction fails for a page or block."""
    pass
