"""
Run the PDF Processor on a local PDF file.

Usage:
    python run_pdf_processor.py <input.pdf> [output.json]

Example:
    python run_pdf_processor.py tests/fixtures/test_physics.pdf

If no output path is given, saves to data/intermediate/document_structures/<name>.json
"""

import sys
import json
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.engines.pdf_processor import PDFProcessor


def main():
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s - %(name)s - %(message)s"
    )

    # Get input file
    if len(sys.argv) < 2:
        print("Usage: python run_pdf_processor.py <input.pdf> [output.json]")
        print("")
        print("Example:")
        print("  python run_pdf_processor.py tests/fixtures/test_physics.pdf")
        sys.exit(1)

    input_path = sys.argv[1]

    # Determine output path
    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
    else:
        output_dir = Path("data/intermediate/document_structures")
        output_dir.mkdir(parents=True, exist_ok=True)
        stem = Path(input_path).stem
        output_path = output_dir / f"{stem}_structure.json"

    # Process
    print(f"[SIA] PDF Processor")
    print(f"[SIA] Input: {input_path}")

    processor = PDFProcessor()

    try:
        doc_structure = processor.process(input_path)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    # Save
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(doc_structure, f, ensure_ascii=False, indent=2)

    # Summary
    content = doc_structure["content"]
    print(f"[SIA] Output: {output_path}")
    print(f"")
    print("=" * 50)
    print("DOCUMENT STRUCTURE SUMMARY")
    print("=" * 50)
    print(f"Source: {doc_structure['metadata']['source_file']}")
    print(f"Pages: {doc_structure['metadata']['page_count']}")
    print(f"Total blocks: {len(content)}")
    print(f"  - Headings: {len([b for b in content if b['type'] == 'heading'])}")
    print(f"  - Paragraphs: {len([b for b in content if b['type'] == 'paragraph'])}")
    print(f"  - Formulas: {len([b for b in content if b['type'] == 'formula'])}")
    print(f"  - Lists: {len([b for b in content if b['type'] == 'list'])}")
    print(f"  - Tables: {len([b for b in content if b['type'] == 'table'])}")
    print(f"  - Images: {len([b for b in content if b['type'] == 'image_ref'])}")
    print("=" * 50)


if __name__ == "__main__":
    main()
