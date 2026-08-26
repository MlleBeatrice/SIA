"""
Tests for the PDF Processor (Tâche 1.1).

Tests:
1. Valid simple PDF → DocumentStructure
2. Multi-page PDF
3. File not found error
4. File is not a PDF
5. Corrupted/unreadable PDF
6. Page count is correct
7. Provenance (page, position) is preserved
8. DocumentStructure conforms to contract
9. Text content is preserved
10. Processor does not depend on any AI provider
"""

import sys
import json
import tempfile
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.engines.pdf_processor import PDFProcessor
from app.engines.pdf_processor.exceptions import (
    FileNotFoundError_,
    InvalidFileError,
    EmptyDocumentError,
)
from app.contracts.document_structure import VALID_CONTENT_TYPES


# ============================================================
# Fixtures
# ============================================================

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"


def get_test_pdf_path() -> Path:
    """Get path to the test PDF fixture. Create it if needed."""
    pdf_path = FIXTURES_DIR / "test_physics.pdf"
    if not pdf_path.exists():
        # Generate the fixture
        sys.path.insert(0, str(FIXTURES_DIR))
        from create_test_pdf import create_test_pdf
        create_test_pdf()
    return pdf_path


def create_minimal_pdf(path: Path, pages: int = 1, text: str = "Hello World"):
    """Create a minimal valid PDF for testing."""
    import fitz
    doc = fitz.open()
    for i in range(pages):
        page = doc.new_page(width=595, height=842)
        page.insert_text((50, 100), f"{text} - Page {i + 1}", fontsize=12)
    doc.save(str(path))
    doc.close()


# ============================================================
# TEST 1: Valid simple PDF → DocumentStructure
# ============================================================

def test_valid_pdf_produces_document_structure():
    """A valid PDF should produce a conforming DocumentStructure."""
    pdf_path = get_test_pdf_path()
    processor = PDFProcessor()

    result = processor.process(str(pdf_path))

    # Top-level structure
    assert "metadata" in result
    assert "educational_profile" in result
    assert "content" in result

    # Metadata
    assert result["metadata"]["source_file"] == "test_physics.pdf"
    assert result["metadata"]["page_count"] == 4
    assert "extraction_date" in result["metadata"]

    # Content
    assert isinstance(result["content"], list)
    assert len(result["content"]) > 0


# ============================================================
# TEST 2: Multi-page PDF
# ============================================================

def test_multi_page_extraction():
    """All pages should be extracted."""
    pdf_path = get_test_pdf_path()
    processor = PDFProcessor()

    result = processor.process(str(pdf_path))

    # Check that content from multiple pages is present
    pages_found = set()
    for block in result["content"]:
        pages_found.add(block["page"])

    assert len(pages_found) >= 3, f"Expected blocks from multiple pages, found: {pages_found}"


# ============================================================
# TEST 3: File not found
# ============================================================

def test_file_not_found():
    """A nonexistent file should raise FileNotFoundError_."""
    processor = PDFProcessor()

    with pytest.raises(FileNotFoundError_):
        processor.process("this_file_does_not_exist.pdf")


# ============================================================
# TEST 4: File is not a PDF
# ============================================================

def test_not_a_pdf():
    """A non-PDF file should raise InvalidFileError."""
    processor = PDFProcessor()

    # Create a temporary text file with .txt extension
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="w") as f:
        f.write("This is not a PDF")
        tmp_path = f.name

    try:
        with pytest.raises(InvalidFileError):
            processor.process(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def test_fake_pdf_extension():
    """A non-PDF file renamed to .pdf should raise InvalidFileError."""
    processor = PDFProcessor()

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False, mode="w") as f:
        f.write("This is not really a PDF, just renamed")
        tmp_path = f.name

    try:
        with pytest.raises(InvalidFileError):
            processor.process(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)


# ============================================================
# TEST 5: Corrupted PDF
# ============================================================

def test_corrupted_pdf():
    """A corrupted PDF should raise InvalidFileError."""
    processor = PDFProcessor()

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False, mode="wb") as f:
        # Write some random bytes that look like a PDF header but are invalid
        f.write(b"%PDF-1.4\n%corrupted garbage data\n")
        f.write(b"\x00" * 100)
        tmp_path = f.name

    try:
        # PyMuPDF may or may not be able to open this — either error is acceptable
        with pytest.raises((InvalidFileError, EmptyDocumentError)):
            processor.process(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)


# ============================================================
# TEST 6: Page count is correct
# ============================================================

def test_page_count():
    """The reported page count should match the actual PDF pages."""
    processor = PDFProcessor()

    # Create a 3-page PDF
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        tmp_path = f.name

    try:
        create_minimal_pdf(Path(tmp_path), pages=3, text="Page test")
        result = processor.process(tmp_path)
        assert result["metadata"]["page_count"] == 3
    finally:
        Path(tmp_path).unlink(missing_ok=True)


# ============================================================
# TEST 7: Provenance (page, position) is preserved
# ============================================================

def test_provenance_preserved():
    """Each content block should have page and position info."""
    pdf_path = get_test_pdf_path()
    processor = PDFProcessor()

    result = processor.process(str(pdf_path))

    for block in result["content"]:
        # Page must be a positive integer
        assert "page" in block
        assert isinstance(block["page"], int)
        assert block["page"] >= 1

        # Position must be present
        assert "position" in block
        pos = block["position"]
        assert "x" in pos
        assert "y" in pos
        assert "width" in pos
        assert "height" in pos


# ============================================================
# TEST 8: DocumentStructure conforms to contract
# ============================================================

def test_structure_conforms_to_contract():
    """All content blocks must use valid types from the contract."""
    pdf_path = get_test_pdf_path()
    processor = PDFProcessor()

    result = processor.process(str(pdf_path))

    for block in result["content"]:
        assert "type" in block
        assert block["type"] in VALID_CONTENT_TYPES, (
            f"Invalid type '{block['type']}' — must be one of {VALID_CONTENT_TYPES}"
        )
        assert "text" in block
        assert "children" in block
        assert isinstance(block["children"], list)
        assert "level" in block


# ============================================================
# TEST 9: Text content is preserved
# ============================================================

def test_text_preserved():
    """The original text should be faithfully preserved (not modified)."""
    pdf_path = get_test_pdf_path()
    processor = PDFProcessor()

    result = processor.process(str(pdf_path))

    # Collect all text
    all_text = " ".join(block["text"] for block in result["content"])

    # Check key phrases are present (from the fixture content)
    assert "Newton" in all_text
    assert "force" in all_text.lower() or "Force" in all_text

    # Check a formula is preserved
    formulas = [b for b in result["content"] if b["type"] == "formula"]
    formula_texts = [f["text"] for f in formulas]
    # At least one formula should contain "=" sign
    has_formula = any("=" in t for t in formula_texts)
    # If no formula detected by heuristic, check it's at least in paragraphs
    if not has_formula:
        all_texts = [b["text"] for b in result["content"]]
        has_formula_in_text = any("F = m" in t or "P = m" in t for t in all_texts)
        assert has_formula_in_text, "Formulas should be present in extracted text"


# ============================================================
# TEST 10: No AI provider dependency
# ============================================================

def test_no_ai_dependency():
    """The PDF Processor must work without any API key or AI provider."""
    import os

    # Ensure no API keys are set
    saved = {}
    for key in ["OPENAI_API_KEY", "IMOLE_API_KEY", "ANTHROPIC_API_KEY"]:
        if key in os.environ:
            saved[key] = os.environ.pop(key)

    try:
        pdf_path = get_test_pdf_path()
        processor = PDFProcessor()
        result = processor.process(str(pdf_path))
        assert len(result["content"]) > 0
    finally:
        # Restore
        os.environ.update(saved)


# ============================================================
# TEST: Headings are detected
# ============================================================

def test_headings_detected():
    """The processor should detect headings based on font size."""
    pdf_path = get_test_pdf_path()
    processor = PDFProcessor()

    result = processor.process(str(pdf_path))

    headings = [b for b in result["content"] if b["type"] == "heading"]
    assert len(headings) >= 1, "At least one heading should be detected"

    # The main title should have level 1 or 2
    title_candidates = [h for h in headings if "Newton" in h["text"]]
    assert len(title_candidates) >= 1, "Title 'Les Lois de Newton' should be detected as heading"


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
