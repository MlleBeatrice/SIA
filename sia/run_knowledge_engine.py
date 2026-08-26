"""
Run the Knowledge Engine on a DocumentStructure file.

Usage:
    python run_knowledge_engine.py <input_json> [output_json]

Example:
    python run_knowledge_engine.py data/intermediate/document_structures/sample.json

If no output path is given, saves to data/intermediate/knowledge_bases/<filename>.json
"""

import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import load_env
from app.providers.llm import get_llm_provider
from app.engines.knowledge_engine import KnowledgeEngine


def main():
    # Load environment variables
    load_env()

    # Get input file
    if len(sys.argv) < 2:
        print("Usage: python run_knowledge_engine.py <input_document_structure.json> [output.json]")
        print("")
        print("Example:")
        print("  python run_knowledge_engine.py tests/fixtures/sample_document_structure.json")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    # Determine output path
    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
    else:
        output_dir = Path("data/intermediate/knowledge_bases")
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{input_path.stem}_knowledge_base.json"

    # Load the DocumentStructure
    print(f"[SIA] Loading DocumentStructure from: {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        document_structure = json.load(f)

    # Create the LLM provider
    print("[SIA] Initializing LLM provider...")
    try:
        llm = get_llm_provider()
    except ValueError as e:
        print(f"ERROR: {e}")
        print("Make sure your .env file has LLM_PROVIDER and the corresponding API key set.")
        sys.exit(1)

    # Run the Knowledge Engine
    print("[SIA] Running Knowledge Engine...")
    engine = KnowledgeEngine(llm)

    try:
        knowledge_base = engine.process(document_structure)
    except Exception as e:
        print(f"ERROR: Knowledge Engine failed: {e}")
        sys.exit(1)

    # Save the result
    engine.save(knowledge_base, str(output_path))

    # Print summary
    elements = knowledge_base["knowledge_elements"]
    print("")
    print("=" * 50)
    print("KNOWLEDGE BASE SUMMARY")
    print("=" * 50)
    print(f"Title: {knowledge_base['metadata']['title']}")
    print(f"Total elements: {len(elements)}")
    print(f"  - Concepts: {len([e for e in elements if e['type'] == 'concept'])}")
    print(f"  - Definitions: {len([e for e in elements if e['type'] == 'definition'])}")
    print(f"  - Formulas: {len([e for e in elements if e['type'] == 'formula'])}")
    print(f"  - Examples: {len([e for e in elements if e['type'] == 'example'])}")
    print(f"Relationships: {len(knowledge_base['relationships'])}")
    print(f"Output: {output_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()
