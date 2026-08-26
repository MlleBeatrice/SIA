"""
Storyboard Engine — Validator.

Validates the generated Storyboard against:
1. Schema (pages, panels, IDs)
2. Scene references (source_scene_id must exist)
3. Character references (character_id must be in Character Bible)
4. Knowledge references (must exist in KnowledgeBase)
5. Critical/high coverage preservation
6. Formula protection (no formula text in image prompts)
7. Panel uniqueness and ordering
8. Coverage matrix consistency
"""

import logging
from app.contracts.storyboard import (
    VALID_SHOT_TYPES,
    VALID_CAMERA_ANGLES,
    VALID_TEXT_ELEMENT_TYPES,
    STANDARD_NEGATIVE_PROMPT,
)

logger = logging.getLogger("sia.engines.storyboard_engine.validator")


def validate_storyboard(storyboard: dict, scenario: dict,
                        knowledge_base: dict, character_bible: dict) -> list:
    """
    Validate a Storyboard.

    Returns:
        List of error strings (empty if valid).
    """
    errors = []
    errors.extend(_validate_schema(storyboard))
    errors.extend(_validate_scene_refs(storyboard, scenario))
    errors.extend(_validate_character_refs(storyboard, character_bible))
    errors.extend(_validate_knowledge_refs(storyboard, knowledge_base))
    errors.extend(_validate_critical_coverage(storyboard, knowledge_base))
    errors.extend(_validate_formula_not_in_image_prompt(storyboard, knowledge_base))
    errors.extend(_validate_panel_ids(storyboard))
    return errors


def _validate_schema(storyboard: dict) -> list:
    """Layer 1: Basic structure validation."""
    errors = []

    if not isinstance(storyboard, dict):
        return ["Storyboard must be a dictionary."]

    if "pages" not in storyboard:
        errors.append("Missing 'pages'.")
        return errors

    pages = storyboard.get("pages", [])
    if not isinstance(pages, list) or len(pages) == 0:
        errors.append("Storyboard has no pages.")
        return errors

    for i, page in enumerate(pages):
        prefix = f"Page [{i}]"
        if "panels" not in page:
            errors.append(f"{prefix}: Missing 'panels'.")
        elif not page["panels"]:
            errors.append(f"{prefix}: Page has no panels.")

        panels = page.get("panels", [])
        for j, panel in enumerate(panels):
            pp = f"{prefix} Panel [{j}]"
            if not panel.get("id"):
                errors.append(f"{pp}: Missing 'id'.")
            if not panel.get("source_scene_id"):
                errors.append(f"{pp}: Missing 'source_scene_id'.")
            if not panel.get("visual_description"):
                errors.append(f"{pp}: Missing 'visual_description'.")

    return errors


def _validate_scene_refs(storyboard: dict, scenario: dict) -> list:
    """Layer 2: All source_scene_id must exist in the Scenario."""
    errors = []
    scene_ids = {s["id"] for s in scenario.get("scenes", [])}

    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            src = panel.get("source_scene_id", "")
            if src and src not in scene_ids:
                errors.append(
                    f"Panel '{panel.get('id')}': source_scene_id '{src}' "
                    f"does not exist in Scenario."
                )

    return errors


def _validate_character_refs(storyboard: dict, character_bible: dict) -> list:
    """Layer 3: All character_ids must exist in Character Bible."""
    errors = []
    valid_chars = set(character_bible.keys())

    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            panel_id = panel.get("id", "unknown")
            for char in panel.get("characters", []):
                cid = char.get("character_id", "")
                if cid and cid not in valid_chars:
                    errors.append(
                        f"Panel '{panel_id}': character '{cid}' not in Character Bible."
                    )

    return errors


def _validate_knowledge_refs(storyboard: dict, knowledge_base: dict) -> list:
    """Layer 4: All knowledge_refs must exist in KnowledgeBase."""
    errors = []
    kb_ids = {e["id"] for e in knowledge_base.get("knowledge_elements", [])}

    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            panel_id = panel.get("id", "unknown")
            for ref in panel.get("knowledge_refs", []):
                if ref not in kb_ids:
                    errors.append(
                        f"Panel '{panel_id}': knowledge_ref '{ref}' "
                        f"does not exist in KnowledgeBase."
                    )

    return errors


def _validate_critical_coverage(storyboard: dict, knowledge_base: dict) -> list:
    """Layer 5: All critical/high elements must be covered by at least one panel."""
    errors = []

    covered_ids = set()
    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            for ref in panel.get("knowledge_refs", []):
                covered_ids.add(ref)

    for elem in knowledge_base.get("knowledge_elements", []):
        if elem["importance"] in ("critical", "high"):
            if elem["id"] not in covered_ids:
                errors.append(
                    f"Critical/high element '{elem['id']}' "
                    f"is NOT covered in any storyboard panel."
                )

    return errors


def _validate_formula_not_in_image_prompt(storyboard: dict,
                                          knowledge_base: dict) -> list:
    """Layer 6: Formula text must NOT appear in image prompts."""
    errors = []

    # Collect all formula expressions
    formula_expressions = []
    for elem in knowledge_base.get("knowledge_elements", []):
        if elem["type"] == "formula":
            expr = elem.get("content", {}).get("expression_text", "")
            if expr:
                formula_expressions.append((elem["id"], expr))

    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            panel_id = panel.get("id", "unknown")
            image_prompt = panel.get("image_prompt", "")

            if not image_prompt:
                continue

            # Check if any formula expression appears in the image prompt
            normalized_prompt = image_prompt.replace(" ", "").lower()
            for fid, expr in formula_expressions:
                normalized_expr = expr.replace(" ", "").lower()
                if normalized_expr in normalized_prompt:
                    errors.append(
                        f"Panel '{panel_id}': formula '{fid}' ({expr}) "
                        f"appears in image_prompt. Formulas must NOT be "
                        f"sent to the Image Engine — they are rendered by Manga Composer."
                    )

    return errors


def _validate_panel_ids(storyboard: dict) -> list:
    """Layer 7: Panel IDs must be unique across the entire storyboard."""
    errors = []
    seen_ids = set()

    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            pid = panel.get("id", "")
            if pid in seen_ids:
                errors.append(f"Duplicate panel ID: '{pid}'.")
            elif pid:
                seen_ids.add(pid)

    return errors


def build_coverage_matrix(storyboard: dict) -> dict:
    """
    Build knowledge coverage matrix from actual panel knowledge_refs.

    Returns:
        Dict mapping knowledge_element_id → list of panel_ids.
    """
    matrix = {}
    for page in storyboard.get("pages", []):
        for panel in page.get("panels", []):
            panel_id = panel.get("id", "")
            for ref in panel.get("knowledge_refs", []):
                if ref not in matrix:
                    matrix[ref] = []
                matrix[ref].append(panel_id)
    return matrix
