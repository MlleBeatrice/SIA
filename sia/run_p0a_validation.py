"""
Run P0-A Validation: generate and display the coverage report.

Usage:
    python run_p0a_validation.py

Reads the already-generated KnowledgeBase and DocumentStructure,
then validates coverage without making any API calls.
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.engines.knowledge_engine.coverage import (
    generate_coverage_report,
    print_coverage_report,
)


def main():
    project_root = Path(__file__).parent

    # Load artifacts
    kb_path = project_root / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    ds_path = project_root / "data" / "intermediate" / "document_structures" / "test_physics_structure.json"

    if not kb_path.exists():
        print(f"ERROR: KnowledgeBase not found at {kb_path}")
        print("Run the Knowledge Engine first.")
        sys.exit(1)

    if not ds_path.exists():
        print(f"ERROR: DocumentStructure not found at {ds_path}")
        print("Run the PDF Processor first.")
        sys.exit(1)

    with open(kb_path, "r", encoding="utf-8") as f:
        knowledge_base = json.load(f)

    with open(ds_path, "r", encoding="utf-8") as f:
        document_structure = json.load(f)

    # Generate and print report
    report = generate_coverage_report(knowledge_base, document_structure)
    print_coverage_report(report)

    # Exit with appropriate code
    if report["verdict"] == "PASS":
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
