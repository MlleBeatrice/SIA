"""
Data Contract: DocumentStructure

This is the output of the PDF Processor and the input of the Knowledge Engine.
It represents the extracted content and structure of a PDF document.
"""


def create_document_structure(source_file: str, page_count: int, content: list,
                              educational_profile: dict = None) -> dict:
    """
    Create a valid DocumentStructure.

    Args:
        source_file: Name of the source PDF file.
        page_count: Total number of pages in the document.
        content: List of content blocks extracted from the PDF.
        educational_profile: Optional educational context.

    Returns:
        A DocumentStructure dictionary conforming to the data contract.
    """
    from datetime import datetime

    return {
        "metadata": {
            "source_file": source_file,
            "page_count": page_count,
            "extraction_date": datetime.now().isoformat()
        },
        "educational_profile": educational_profile or {},
        "content": content
    }


def create_content_block(block_type: str, text: str, page: int,
                         position: dict = None, level: int = 0,
                         children: list = None) -> dict:
    """
    Create a content block for the DocumentStructure.

    Args:
        block_type: One of: heading, paragraph, list, formula, table, image_ref
        text: The text content of this block.
        page: Page number where this block appears.
        position: Bounding box {x, y, width, height} if available.
        level: Heading level (1-6) for headings, 0 otherwise.
        children: Optional nested content blocks.

    Returns:
        A content block dictionary.
    """
    return {
        "type": block_type,
        "text": text,
        "page": page,
        "position": position or {"x": 0, "y": 0, "width": 0, "height": 0},
        "level": level,
        "children": children or []
    }


# Valid content block types
VALID_CONTENT_TYPES = ["heading", "paragraph", "list", "formula", "table", "image_ref"]
