"""
PDF Processor — Main implementation.

Extracts structured content from a PDF file and produces a DocumentStructure.

Responsibilities:
- Open and validate the PDF file
- Extract text content page by page
- Preserve position/bounding box information (provenance)
- Detect headings, paragraphs, formulas (heuristic), lists, tables, images
- Produce a valid DocumentStructure conforming to the data contract

Does NOT:
- Perform pedagogical analysis
- Decide what is important
- Convert formulas to LaTeX
- Require any API key or LLM provider
"""

import logging
import re
from datetime import datetime
from pathlib import Path

import fitz  # PyMuPDF (pymupdf package)

from app.contracts.document_structure import (
    create_document_structure,
    create_content_block,
    VALID_CONTENT_TYPES,
)
from app.engines.pdf_processor.exceptions import (
    FileNotFoundError_,
    InvalidFileError,
    EmptyDocumentError,
    ExtractionError,
)

logger = logging.getLogger("sia.engines.pdf_processor")


# Heuristics for detecting content types
# These patterns suggest a line might be a mathematical formula
FORMULA_PATTERNS = [
    r"^[A-Za-z]\s*=\s*.+",         # X = ...
    r"^.+=\s*[A-Za-z]",             # ... = X
    r"[×÷±∑∫√∞≈≠≤≥∝∂∆πθλμσ]",     # Math symbols
    r"\b\d+\s*[×\*]\s*\d+",         # number × number
    r"[a-z]\^[0-9{]",               # x^2, x^{n}
    r"\\frac\{",                     # LaTeX fraction
    r"\\sqrt",                       # LaTeX sqrt
]

# Minimum font size ratio to consider text as a heading
HEADING_FONT_SIZE_RATIO = 1.2


class PDFProcessor:
    """
    Extracts structured content from a PDF file.

    Usage:
        processor = PDFProcessor()
        doc_structure = processor.process("path/to/document.pdf")
    """

    def process(self, pdf_path: str) -> dict:
        """
        Process a PDF file and produce a DocumentStructure.

        Args:
            pdf_path: Path to the local PDF file.

        Returns:
            A DocumentStructure dictionary conforming to the data contract.

        Raises:
            FileNotFoundError_: If the file does not exist.
            InvalidFileError: If the file is not a valid PDF.
            EmptyDocumentError: If the PDF has no pages.
            ExtractionError: If content extraction fails critically.
        """
        # 1. Validate the file
        path = self._validate_file(pdf_path)

        # 2. Open the PDF
        doc = self._open_pdf(path)

        try:
            page_count = len(doc)
            logger.info(
                "Processing PDF: %s (%d pages)",
                path.name, page_count
            )

            if page_count == 0:
                raise EmptyDocumentError(
                    f"PDF has no pages: {path.name}"
                )

            # 3. Extract content page by page
            all_blocks = []
            for page_num in range(page_count):
                logger.info("  Extracting page %d/%d...", page_num + 1, page_count)
                page = doc[page_num]
                page_blocks = self._extract_page(page, page_num + 1)
                all_blocks.extend(page_blocks)

            logger.info(
                "Extraction complete: %d content blocks from %d pages",
                len(all_blocks), page_count
            )

            # 4. Build the DocumentStructure
            doc_structure = create_document_structure(
                source_file=path.name,
                page_count=page_count,
                content=all_blocks,
            )

            return doc_structure

        finally:
            doc.close()

    def _validate_file(self, pdf_path: str) -> Path:
        """Validate that the file exists and has a .pdf extension."""
        path = Path(pdf_path)

        if not path.exists():
            raise FileNotFoundError_(
                f"File not found: {pdf_path}"
            )

        if not path.is_file():
            raise InvalidFileError(
                f"Path is not a file: {pdf_path}"
            )

        if path.suffix.lower() != ".pdf":
            raise InvalidFileError(
                f"File does not have .pdf extension: {path.name}"
            )

        return path

    def _open_pdf(self, path: Path) -> fitz.Document:
        """Open the PDF file with PyMuPDF."""
        try:
            doc = fitz.open(str(path))
            return doc
        except Exception as e:
            raise InvalidFileError(
                f"Cannot open PDF file '{path.name}': {e}"
            )

    def _extract_page(self, page: fitz.Page, page_number: int) -> list:
        """
        Extract content blocks from a single page.

        Uses PyMuPDF's text extraction with block-level detail
        to preserve position information.

        Args:
            page: A PyMuPDF Page object.
            page_number: 1-based page number.

        Returns:
            List of content block dictionaries.
        """
        blocks = []

        try:
            # Get text blocks with position info
            # dict extraction gives us spans with font info
            page_dict = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)
        except Exception as e:
            logger.warning(
                "Could not extract text from page %d: %s", page_number, e
            )
            return blocks

        # Calculate the median font size for this page (to detect headings)
        all_font_sizes = []
        for block in page_dict.get("blocks", []):
            if block.get("type") == 0:  # text block
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        size = span.get("size", 0)
                        if size > 0:
                            all_font_sizes.append(size)

        median_size = sorted(all_font_sizes)[len(all_font_sizes) // 2] if all_font_sizes else 12

        # Extract images references
        image_list = page.get_images(full=True)
        for img_index, img in enumerate(image_list):
            # Get image bounding box if possible
            try:
                img_rects = page.get_image_rects(img[0])
                if img_rects:
                    rect = img_rects[0]
                    position = {
                        "x": round(rect.x0, 1),
                        "y": round(rect.y0, 1),
                        "width": round(rect.width, 1),
                        "height": round(rect.height, 1),
                    }
                else:
                    position = {"x": 0, "y": 0, "width": 0, "height": 0}
            except Exception:
                position = {"x": 0, "y": 0, "width": 0, "height": 0}

            blocks.append(create_content_block(
                block_type="image_ref",
                text=f"[Image {img_index + 1} on page {page_number}]",
                page=page_number,
                position=position,
            ))

        # Process text blocks
        for block in page_dict.get("blocks", []):
            if block.get("type") != 0:  # skip non-text blocks
                continue

            bbox = block.get("bbox", (0, 0, 0, 0))
            position = {
                "x": round(bbox[0], 1),
                "y": round(bbox[1], 1),
                "width": round(bbox[2] - bbox[0], 1),
                "height": round(bbox[3] - bbox[1], 1),
            }

            # Collect all text and font info from this block
            block_text = ""
            block_font_sizes = []
            is_bold = False

            for line in block.get("lines", []):
                line_text = ""
                for span in line.get("spans", []):
                    line_text += span.get("text", "")
                    block_font_sizes.append(span.get("size", 12))
                    if "bold" in span.get("font", "").lower():
                        is_bold = True
                if line_text.strip():
                    if block_text:
                        block_text += " "
                    block_text += line_text.strip()

            if not block_text.strip():
                continue

            text = block_text.strip()

            # Determine block type
            block_type = self._classify_block(
                text=text,
                font_sizes=block_font_sizes,
                median_size=median_size,
                is_bold=is_bold,
            )

            # Determine heading level
            level = 0
            if block_type == "heading":
                avg_size = sum(block_font_sizes) / len(block_font_sizes) if block_font_sizes else 12
                if avg_size >= median_size * 1.6:
                    level = 1
                elif avg_size >= median_size * 1.3:
                    level = 2
                else:
                    level = 3

            blocks.append(create_content_block(
                block_type=block_type,
                text=text,
                page=page_number,
                position=position,
                level=level,
            ))

        return blocks

    def _classify_block(self, text: str, font_sizes: list,
                        median_size: float, is_bold: bool) -> str:
        """
        Classify a text block into a content type using heuristics.

        This is a best-effort classification. The Knowledge Engine
        will perform deeper pedagogical analysis later.

        Args:
            text: The block's text content.
            font_sizes: List of font sizes in this block.
            median_size: Median font size of the page.
            is_bold: Whether the block contains bold text.

        Returns:
            A content type string.
        """
        avg_size = sum(font_sizes) / len(font_sizes) if font_sizes else 12

        # Heading detection: larger font or short bold text
        if avg_size >= median_size * HEADING_FONT_SIZE_RATIO:
            # Check if it's actually a formula before classifying as heading
            if self._looks_like_formula(text):
                return "formula"
            # Short text with larger font is likely a heading
            if len(text) < 150:
                return "heading"

        if is_bold and len(text) < 100 and "\n" not in text:
            # Check formula first
            if self._looks_like_formula(text):
                return "formula"
            return "heading"

        # Formula detection (heuristic)
        if self._looks_like_formula(text):
            return "formula"

        # List detection
        if self._looks_like_list(text):
            return "list"

        # Default: paragraph
        return "paragraph"

    def _looks_like_formula(self, text: str) -> bool:
        """
        Heuristic check if text might be a mathematical formula.

        IMPORTANT: This is a conservative heuristic. It may miss formulas
        or misidentify short expressions. The Knowledge Engine will
        perform deeper analysis later.

        Does NOT modify the text. Only classifies.
        """
        # Very short text with math-like pattern
        stripped = text.strip()

        # Skip long texts (formulas are usually short)
        if len(stripped) > 80:
            return False

        # Skip if it starts like a regular sentence
        if stripped and stripped[0].islower() and " " in stripped[:20]:
            return False

        # Check against formula patterns
        for pattern in FORMULA_PATTERNS:
            if re.search(pattern, stripped):
                return True

        return False

    def _looks_like_list(self, text: str) -> bool:
        """
        Heuristic check if text is a list item.
        """
        stripped = text.strip()

        # Bullet points
        if stripped.startswith(("•", "–", "-", "—", "►", "▪", "○")):
            return True

        # Numbered lists
        if re.match(r"^\d+[\.\)]\s", stripped):
            return True

        # Letter lists
        if re.match(r"^[a-z][\.\)]\s", stripped):
            return True

        return False
