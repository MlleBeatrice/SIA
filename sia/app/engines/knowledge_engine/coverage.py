"""
Knowledge Engine — Coverage Report.

Produces a structured report comparing KnowledgeBase content
against expected elements from the source document.

Simple, deterministic, no API calls needed.
"""

import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger("sia.engines.knowledge_engine.coverage")


def generate_coverage_report(
    knowledge_base: dict,
    document_structure: dict,
    expected_elements: dict = None,
) -> dict:
    """
    Generate a P0-A coverage report.

    Args:
        knowledge_base: The KnowledgeBase to evaluate.
        document_structure: The source DocumentStructure.
        expected_elements: Optional dict with expected counts/items for validation.

    Returns:
        A report dictionary with coverage metrics and PASS/FAIL verdict.
    """
    elements = knowledge_base.get("knowledge_elements", [])
    relationships = knowledge_base.get("relationships", [])
    content_blocks = document_structure.get("content", [])

    # Count by type
    concepts = [e for e in elements if e["type"] == "concept"]
    definitions = [e for e in elements if e["type"] == "definition"]
    formulas = [e for e in elements if e["type"] == "formula"]
    examples = [e for e in elements if e["type"] == "example"]

    # Count by importance
    critical = [e for e in elements if e.get("importance") == "critical"]
    high = [e for e in elements if e.get("importance") == "high"]
    medium = [e for e in elements if e.get("importance") == "medium"]
    low = [e for e in elements if e.get("importance") == "low"]

    # Provenance completeness
    has_provenance = [e for e in elements if e.get("provenance", {}).get("original_text")]
    has_position = [
        e for e in elements
        if e.get("provenance", {}).get("position")
        and e["provenance"]["position"] != {}
    ]

    # Source document stats
    source_formulas = [b for b in content_blocks if b.get("type") == "formula"]
    source_headings = [b for b in content_blocks if b.get("type") == "heading"]
    source_paragraphs = [b for b in content_blocks if b.get("type") == "paragraph"]

    # Formula validation: check each KB formula exists in source
    formula_validation = []
    for f in formulas:
        expr = f["content"].get("expression_text", "").strip()
        found_in_source = False
        for src in source_formulas:
            src_text = src.get("text", "").strip()
            if expr.replace(" ", "") in src_text.replace(" ", ""):
                found_in_source = True
                break
        formula_validation.append({
            "id": f["id"],
            "expression": expr,
            "found_in_source": found_in_source,
        })

    # Determine validation status
    all_formulas_valid = all(fv["found_in_source"] for fv in formula_validation)

    # Default expected elements (for the Newton physics fixture)
    if expected_elements is None:
        expected_elements = {
            "min_concepts": 3,
            "min_definitions": 1,
            "min_formulas": 2,
            "min_examples": 1,
            "min_relationships": 1,
        }

    # Check expected coverage
    issues = []
    if len(concepts) < expected_elements.get("min_concepts", 0):
        issues.append(f"Concepts: {len(concepts)} < {expected_elements['min_concepts']} expected")
    if len(definitions) < expected_elements.get("min_definitions", 0):
        issues.append(f"Definitions: {len(definitions)} < {expected_elements['min_definitions']} expected")
    if len(formulas) < expected_elements.get("min_formulas", 0):
        issues.append(f"Formulas: {len(formulas)} < {expected_elements['min_formulas']} expected")
    if len(examples) < expected_elements.get("min_examples", 0):
        issues.append(f"Examples: {len(examples)} < {expected_elements['min_examples']} expected")
    if len(relationships) < expected_elements.get("min_relationships", 0):
        issues.append(f"Relationships: {len(relationships)} < {expected_elements['min_relationships']} expected")
    if not all_formulas_valid:
        issues.append("Some formulas not found in source document")

    # Verdict
    verdict = "PASS" if len(issues) == 0 else "FAIL"

    report = {
        "source": document_structure.get("metadata", {}).get("source_file", "unknown"),
        "pages": document_structure.get("metadata", {}).get("page_count", 0),
        "source_blocks": len(content_blocks),
        "source_formulas": len(source_formulas),
        "source_headings": len(source_headings),
        "detected": {
            "total_elements": len(elements),
            "concepts": len(concepts),
            "definitions": len(definitions),
            "formulas": len(formulas),
            "examples": len(examples),
            "relationships": len(relationships),
        },
        "importance": {
            "critical": len(critical),
            "high": len(high),
            "medium": len(medium),
            "low": len(low),
        },
        "provenance": {
            "with_original_text": len(has_provenance),
            "with_position": len(has_position),
            "without_provenance": len(elements) - len(has_provenance),
        },
        "formula_validation": formula_validation,
        "all_formulas_valid": all_formulas_valid,
        "issues": issues,
        "verdict": verdict,
    }

    return report


def print_coverage_report(report: dict):
    """Print a human-readable coverage report."""
    print("")
    print("=" * 60)
    print("P0-A KNOWLEDGE COVERAGE REPORT")
    print("=" * 60)
    print(f"Source:               {report['source']}")
    print(f"Pages:                {report['pages']}")
    print(f"Source blocks:        {report['source_blocks']}")
    print(f"Source formulas:      {report['source_formulas']}")
    print("")
    print("--- Detected Elements ---")
    d = report["detected"]
    print(f"Total elements:       {d['total_elements']}")
    print(f"  Concepts:           {d['concepts']}")
    print(f"  Definitions:        {d['definitions']}")
    print(f"  Formulas:           {d['formulas']}")
    print(f"  Examples:           {d['examples']}")
    print(f"  Relationships:      {d['relationships']}")
    print("")
    print("--- Importance ---")
    imp = report["importance"]
    print(f"  Critical:           {imp['critical']}")
    print(f"  High:               {imp['high']}")
    print(f"  Medium:             {imp['medium']}")
    print(f"  Low:                {imp['low']}")
    print("")
    print("--- Provenance ---")
    prov = report["provenance"]
    print(f"  With original_text: {prov['with_original_text']}")
    print(f"  With position:      {prov['with_position']}")
    print(f"  Without provenance: {prov['without_provenance']}")
    print("")
    print("--- Formula Validation ---")
    for fv in report["formula_validation"]:
        status = "✓" if fv["found_in_source"] else "✗"
        print(f"  {status} {fv['id']}: {fv['expression']}")
    print(f"  All formulas valid: {report['all_formulas_valid']}")
    print("")

    if report["issues"]:
        print("--- Issues ---")
        for issue in report["issues"]:
            print(f"  ✗ {issue}")
    else:
        print("--- No Issues ---")

    print("")
    print(f"VERDICT: {report['verdict']}")
    print("=" * 60)
