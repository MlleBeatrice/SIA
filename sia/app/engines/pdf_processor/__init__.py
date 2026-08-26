"""
PDF Processor — Extracts structured content from PDF files.

Transforms a local PDF file into a DocumentStructure conforming
to the data contract defined in app/contracts/document_structure.py.

This module does NOT perform pedagogical analysis.
It only extracts and preserves the document content and structure.
"""

from app.engines.pdf_processor.processor import PDFProcessor

__all__ = ["PDFProcessor"]
