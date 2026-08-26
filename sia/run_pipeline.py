"""
SIA P0 — Run the complete pipeline on a real PDF.

Usage:
    python run_pipeline.py [pdf_path]

If no PDF is given, uses the test fixture (tests/fixtures/test_physics.pdf).

Requires:
    - IMOLE_API_KEY set in .env
    - LLM_PROVIDER=imole in .env
    - IMAGE_PROVIDER=imole in .env
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from app.config import load_env, get_imole_api_key, get_llm_provider as get_llm_name
from app.providers.llm import get_llm_provider
from app.providers.image import get_image_provider
from app.pipeline import Pipeline


def main():
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(name)s | %(message)s"
    )

    # Load environment
    load_env()

    # Determine PDF path
    if len(sys.argv) >= 2:
        pdf_path = sys.argv[1]
    else:
        pdf_path = "tests/fixtures/test_physics.pdf"

    if not Path(pdf_path).exists():
        print(f"ERROR: PDF not found: {pdf_path}")
        sys.exit(1)

    # Check API key
    api_key = get_imole_api_key()
    if not api_key:
        print("ERROR: IMOLE_API_KEY is not set in .env")
        print("Set it and try again.")
        sys.exit(1)

    # Create providers
    print("=" * 60)
    print("STORY INTELLIGENCE ACADEMY — P0 PIPELINE")
    print("=" * 60)
    print(f"PDF:      {pdf_path}")
    print(f"Provider: {get_llm_name()}")
    print(f"API Key:  {'*' * 8}...{api_key[-4:]}")
    print("=" * 60)
    print()

    try:
        llm = get_llm_provider()
        image_provider = get_image_provider()
    except Exception as e:
        print(f"ERROR: Could not initialize providers: {e}")
        sys.exit(1)

    # Create output directory with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"data/output/run_{timestamp}"

    # Run pipeline
    pipeline = Pipeline(llm, image_provider, output_dir=output_dir)

    print("Starting pipeline...\n")
    report = pipeline.run(pdf_path)

    # Display results
    print()
    print("=" * 60)
    print("PIPELINE RESULT")
    print("=" * 60)
    print(f"Status:     {report['status']}")
    print(f"Duration:   {report.get('duration_seconds', 0):.1f}s")
    print(f"Output:     {output_dir}/")
    print()

    if report["status"] == "PASS":
        steps = report.get("steps", {})

        # Knowledge
        ke = steps.get("knowledge_engine", {})
        print(f"Knowledge:  {ke.get('total_elements', 0)} elements")
        print(f"  Concepts:     {ke.get('concepts', 0)}")
        print(f"  Definitions:  {ke.get('definitions', 0)}")
        print(f"  Formulas:     {ke.get('formulas', 0)}")
        print(f"  Examples:     {ke.get('examples', 0)}")
        print()

        # Story
        st = steps.get("story_engine", {})
        print(f"Story:      {st.get('scenes', 0)} scenes")
        print()

        # Storyboard
        sb = steps.get("storyboard_engine", {})
        print(f"Storyboard: {sb.get('pages', 0)} pages, {sb.get('panels', 0)} panels")
        print()

        # Images
        img = steps.get("image_engine", {})
        print(f"Images:     {img.get('illustrations', 0)} generated")
        print()

        # Manga
        mc = steps.get("manga_composer", {})
        print(f"Manga:      {mc.get('pages_generated', 0)} pages")
        print(f"  Coverage: {mc.get('coverage_percentage', 0):.0f}%")
        print(f"  PDF:      {mc.get('pdf_path', 'N/A')}")
        print()

        print("=" * 60)
        print("FILES GENERATED:")
        print("=" * 60)
        out = Path(output_dir)
        if out.exists():
            for f in sorted(out.rglob("*")):
                if f.is_file():
                    size = f.stat().st_size
                    print(f"  {f.relative_to(out)}  ({size:,} bytes)")

    else:
        error = report.get("error", {})
        print(f"FAILED at: {error.get('step', 'unknown')}")
        print(f"Error:     {error.get('message', 'unknown')}")

    print()
    print("=" * 60)
    print(f"Full report: {output_dir}/pipeline_report.json")
    print("=" * 60)


if __name__ == "__main__":
    main()
