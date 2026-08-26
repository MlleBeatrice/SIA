"""
Story Engine — Validator.

Multi-layer validation of the generated Scenario:
1. Schema validation
2. Knowledge references validation
3. Character references validation
4. Critical/high coverage validation
5. Formula preservation validation
6. Definition preservation validation
7. Coverage matrix validation
"""

import logging
from app.characters import get_all_character_ids
from app.contracts.scenario import VALID_PRESENTATION_FORMS, VALID_EMOTIONS

logger = logging.getLogger("sia.engines.story_engine.validator")


def validate_scenario(scenario: dict, knowledge_base: dict,
                      character_bible: dict) -> list:
    """
    Validate a Scenario against KnowledgeBase and Character Bible.

    Args:
        scenario: The generated Scenario.
        knowledge_base: The source KnowledgeBase.
        character_bible: The Character Bible.

    Returns:
        List of validation error strings (empty if valid).
    """
    errors = []
    errors.extend(_validate_schema(scenario))
    errors.extend(_validate_knowledge_refs(scenario, knowledge_base))
    errors.extend(_validate_character_refs(scenario, character_bible))
    errors.extend(_validate_critical_coverage(scenario, knowledge_base))
    errors.extend(_validate_formula_preservation(scenario, knowledge_base))
    errors.extend(_validate_definition_preservation(scenario, knowledge_base))
    errors.extend(_validate_coverage_matrix(scenario))
    return errors


def _validate_schema(scenario: dict) -> list:
    """Layer 1: Basic schema validation."""
    errors = []

    if not isinstance(scenario, dict):
        return ["Scenario must be a dictionary."]

    if "title" not in scenario:
        errors.append("Missing 'title'.")

    if "scenes" not in scenario:
        errors.append("Missing 'scenes'.")
        return errors

    scenes = scenario.get("scenes", [])
    if not isinstance(scenes, list):
        errors.append("'scenes' must be a list.")
        return errors

    if len(scenes) == 0:
        errors.append("Scenario has no scenes.")

    # Validate each scene
    seen_scene_ids = set()
    for i, scene in enumerate(scenes):
        prefix = f"Scene [{i}]"

        scene_id = scene.get("id")
        if not scene_id:
            errors.append(f"{prefix}: Missing 'id'.")
        elif scene_id in seen_scene_ids:
            errors.append(f"{prefix}: Duplicate scene ID '{scene_id}'.")
        else:
            seen_scene_ids.add(scene_id)

        if "knowledge_refs" not in scene:
            errors.append(f"{prefix} ({scene_id}): Missing 'knowledge_refs'.")

        # Validate dialogues
        dialogues = scene.get("dialogues", [])
        if isinstance(dialogues, list):
            for j, dlg in enumerate(dialogues):
                if not dlg.get("character_id"):
                    errors.append(f"{prefix} ({scene_id}) dialogue [{j}]: Missing 'character_id'.")
                if not dlg.get("text"):
                    errors.append(f"{prefix} ({scene_id}) dialogue [{j}]: Missing 'text'.")

    return errors


def _validate_knowledge_refs(scenario: dict, knowledge_base: dict) -> list:
    """Layer 2: All knowledge_refs must reference existing KnowledgeBase elements."""
    errors = []
    kb_ids = {e["id"] for e in knowledge_base.get("knowledge_elements", [])}

    for scene in scenario.get("scenes", []):
        scene_id = scene.get("id", "unknown")
        for ref in scene.get("knowledge_refs", []):
            if ref not in kb_ids:
                errors.append(
                    f"Scene '{scene_id}': knowledge_ref '{ref}' does not exist in KnowledgeBase."
                )

    return errors


def _validate_character_refs(scenario: dict, character_bible: dict) -> list:
    """Layer 3: All characters must exist in the Character Bible."""
    errors = []
    valid_chars = set(character_bible.keys())

    # Check characters_used
    for char_id in scenario.get("characters_used", []):
        if char_id not in valid_chars:
            errors.append(f"characters_used: '{char_id}' not in Character Bible.")

    # Check dialogues
    for scene in scenario.get("scenes", []):
        scene_id = scene.get("id", "unknown")
        for dlg in scene.get("dialogues", []):
            char_id = dlg.get("character_id", "")
            if char_id and char_id not in valid_chars:
                errors.append(
                    f"Scene '{scene_id}': character '{char_id}' not in Character Bible."
                )

    return errors


def _validate_critical_coverage(scenario: dict, knowledge_base: dict) -> list:
    """Layer 4: All critical and high elements must be covered."""
    errors = []

    # Collect all knowledge_refs from all scenes
    covered_ids = set()
    for scene in scenario.get("scenes", []):
        for ref in scene.get("knowledge_refs", []):
            covered_ids.add(ref)

    # Check critical and high elements
    for elem in knowledge_base.get("knowledge_elements", []):
        if elem["importance"] in ("critical", "high"):
            if elem["id"] not in covered_ids:
                errors.append(
                    f"Critical/high element '{elem['id']}' ({elem['type']}: "
                    f"{elem.get('content', {}).get('name', elem.get('content', {}).get('term', elem.get('content', {}).get('expression_text', '')))})"
                    f" is NOT covered in any scene."
                )

    return errors


def _validate_formula_preservation(scenario: dict, knowledge_base: dict) -> list:
    """
    Layer 5: Critical formulas must be referenced AND their exact expression
    must appear in the scene content (dialogues, narration, or description).

    A formula is considered preserved if its normalized expression_text
    appears in the textual content of at least one scene that references it.

    Normalization strategy:
    - Strip whitespace
    - Collapse multiple spaces to one
    - Compare case-sensitively (formulas are case-sensitive: F ≠ f)
    - Allow minor spacing differences (e.g., "F = m × a" vs "F=m×a")
    """
    errors = []

    # Get critical formulas from KnowledgeBase
    critical_formulas = [
        e for e in knowledge_base.get("knowledge_elements", [])
        if e["type"] == "formula" and e["importance"] == "critical"
    ]

    # Collect all knowledge_refs from all scenes
    covered_ids = set()
    for scene in scenario.get("scenes", []):
        for ref in scene.get("knowledge_refs", []):
            covered_ids.add(ref)

    for formula in critical_formulas:
        fid = formula["id"]
        expression = formula.get("content", {}).get("expression_text", "")

        # Check 1: Is it referenced at all?
        if fid not in covered_ids:
            errors.append(
                f"Critical formula '{fid}' ({expression}) is not referenced in any scene."
            )
            continue

        # Check 2: Does the exact expression appear in the scene content?
        if expression:
            found = _formula_appears_in_scenario(expression, fid, scenario)
            if not found:
                errors.append(
                    f"Critical formula '{fid}': expression '{expression}' "
                    f"is referenced but does NOT appear in scene content. "
                    f"The exact formula must be present in dialogues or narration."
                )

    return errors


def _validate_definition_preservation(scenario: dict, knowledge_base: dict) -> list:
    """
    Layer 6: Critical/high definitions must be referenced AND have
    meaningful pedagogical content in the associated scene.

    A definition is considered preserved if:
    - Its ID is referenced in at least one scene's knowledge_refs
    - The scene contains textual content (dialogue or narration) that
      includes the definition term or part of the definition source
    """
    errors = []

    important_defs = [
        e for e in knowledge_base.get("knowledge_elements", [])
        if e["type"] == "definition" and e["importance"] in ("critical", "high")
    ]

    for defn in important_defs:
        did = defn["id"]
        term = defn.get("content", {}).get("term", "")
        def_source = defn.get("content", {}).get("definition_source", "")

        # Find scenes that reference this definition
        referencing_scenes = [
            scene for scene in scenario.get("scenes", [])
            if did in scene.get("knowledge_refs", [])
        ]

        if not referencing_scenes:
            errors.append(
                f"Definition '{did}' (term='{term}') is not referenced in any scene."
            )
            continue

        # Check that the term or part of the definition appears in scene content
        found_content = False
        for scene in referencing_scenes:
            scene_text = _get_scene_text(scene)
            # Check if the term appears in the scene content
            if term and term.lower() in scene_text.lower():
                found_content = True
                break
            # Or if a significant portion of definition_source appears
            if def_source and len(def_source) > 10:
                # Check for at least a key phrase (first 50 chars worth)
                key_phrase = def_source[:50].strip()
                if key_phrase.lower() in scene_text.lower():
                    found_content = True
                    break

        if not found_content and term:
            errors.append(
                f"Definition '{did}' (term='{term}') is referenced but "
                f"the term does not appear in scene content."
            )

    return errors


def _formula_appears_in_scenario(expression: str, formula_id: str,
                                 scenario: dict) -> bool:
    """
    Check if the exact formula expression appears in scene content.

    Searches in scenes that reference this formula_id.
    Applies normalization to handle minor spacing differences.

    Normalization strategy:
    - Remove all whitespace for comparison
    - This allows "F = m × a" to match "F=m×a" or "F = m×a"
    - But "force = masse × accélération" will NOT match "F = m × a"
    """
    normalized_expr = _normalize_formula(expression)

    # Search only in scenes that reference this formula
    for scene in scenario.get("scenes", []):
        if formula_id not in scene.get("knowledge_refs", []):
            continue

        scene_text = _get_scene_text(scene)
        normalized_scene = _normalize_formula(scene_text)

        if normalized_expr in normalized_scene:
            return True

    return False


def _normalize_formula(text: str) -> str:
    """
    Normalize a formula string for comparison.

    Strategy: remove all whitespace characters.
    This handles differences like "F = m × a" vs "F=m×a" vs "F = m×a".
    The comparison remains case-sensitive (F ≠ f in physics).
    """
    return "".join(text.split())


def _get_scene_text(scene: dict) -> str:
    """
    Extract all textual content from a scene for validation.

    Includes:
    - All dialogue texts
    - Narration text
    - Description text
    """
    parts = []

    # Description
    desc = scene.get("description", "")
    if desc:
        parts.append(desc)

    # Narration
    narration = scene.get("narration", "")
    if narration:
        parts.append(narration)

    # Dialogues
    for dlg in scene.get("dialogues", []):
        text = dlg.get("text", "")
        if text:
            parts.append(text)

    return " ".join(parts)


def _validate_coverage_matrix(scenario: dict) -> list:
    """Layer 7: Coverage matrix must match actual knowledge_refs in scenes."""
    errors = []

    matrix = scenario.get("coverage_matrix", {})
    if not matrix:
        return []  # Matrix is optional but recommended

    # Rebuild matrix from scenes
    actual_matrix = {}
    for scene in scenario.get("scenes", []):
        scene_id = scene.get("id", "")
        for ref in scene.get("knowledge_refs", []):
            if ref not in actual_matrix:
                actual_matrix[ref] = []
            actual_matrix[ref].append(scene_id)

    # Check declared matrix matches actual
    for ke_id, declared_scenes in matrix.items():
        actual_scenes = actual_matrix.get(ke_id, [])
        for s in declared_scenes:
            if s not in actual_scenes:
                errors.append(
                    f"Coverage matrix: '{ke_id}' declares scene '{s}' "
                    f"but knowledge_refs don't confirm it."
                )

    return errors


def build_coverage_matrix(scenario: dict) -> dict:
    """
    Build the coverage matrix from the actual scene knowledge_refs.

    This is computed from the data, not trusted from LLM output.

    Returns:
        Dict mapping knowledge_element_id → list of scene_ids.
    """
    matrix = {}
    for scene in scenario.get("scenes", []):
        scene_id = scene.get("id", "")
        for ref in scene.get("knowledge_refs", []):
            if ref not in matrix:
                matrix[ref] = []
            matrix[ref].append(scene_id)
    return matrix
