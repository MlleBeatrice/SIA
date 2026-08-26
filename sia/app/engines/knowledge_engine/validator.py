"""
Knowledge Engine — Validator.

Validates that a KnowledgeBase output from the LLM is correct and complete.
Never trust LLM output blindly.
"""

from app.contracts.knowledge_base import (
    VALID_ELEMENT_TYPES,
    VALID_IMPORTANCE_LEVELS,
    VALID_RELATIONSHIP_TYPES,
)


class ValidationError(Exception):
    """Raised when the KnowledgeBase fails validation."""
    pass


def validate_knowledge_base(kb: dict) -> list:
    """
    Validate a KnowledgeBase dictionary.

    Args:
        kb: The KnowledgeBase to validate.

    Returns:
        List of validation errors (empty if valid).

    Raises:
        ValidationError: If critical validation fails.
    """
    errors = []

    # 1. Check top-level structure
    if not isinstance(kb, dict):
        raise ValidationError("KnowledgeBase must be a dictionary.")

    if "knowledge_elements" not in kb:
        raise ValidationError("KnowledgeBase must contain 'knowledge_elements'.")

    elements = kb.get("knowledge_elements", [])
    if not isinstance(elements, list):
        raise ValidationError("'knowledge_elements' must be a list.")

    if len(elements) == 0:
        errors.append("No knowledge elements found.")

    # 2. Check each element
    seen_ids = set()
    # Types that are valid for elements (excluding "relationship" which goes in relationships array)
    valid_element_types = ["concept", "definition", "formula", "example"]

    for i, element in enumerate(elements):
        prefix = f"Element [{i}]"

        # ID check
        element_id = element.get("id")
        if not element_id:
            errors.append(f"{prefix}: Missing 'id'.")
        elif element_id in seen_ids:
            errors.append(f"{prefix}: Duplicate ID '{element_id}'.")
        else:
            seen_ids.add(element_id)

        # Type check
        element_type = element.get("type")
        if element_type not in valid_element_types:
            errors.append(
                f"{prefix} (id={element_id}): Invalid type '{element_type}'. "
                f"Must be one of: {valid_element_types}"
            )

        # Importance check
        importance = element.get("importance")
        if importance not in VALID_IMPORTANCE_LEVELS:
            errors.append(
                f"{prefix} (id={element_id}): Invalid importance '{importance}'. "
                f"Must be one of: {VALID_IMPORTANCE_LEVELS}"
            )

        # Provenance check
        provenance = element.get("provenance")
        if not provenance:
            errors.append(f"{prefix} (id={element_id}): Missing 'provenance'.")
        elif not isinstance(provenance, dict):
            errors.append(f"{prefix} (id={element_id}): 'provenance' must be a dict.")
        else:
            if "original_text" not in provenance or not provenance["original_text"]:
                errors.append(
                    f"{prefix} (id={element_id}): Missing 'original_text' in provenance."
                )

        # Content check
        content = element.get("content")
        if not content:
            errors.append(f"{prefix} (id={element_id}): Missing 'content'.")
        elif isinstance(content, dict):
            # Type-specific validations
            if element_type == "formula":
                errors.extend(_validate_formula(element_id, content))
            elif element_type == "definition":
                errors.extend(_validate_definition(element_id, content))
            elif element_type == "concept":
                errors.extend(_validate_concept(element_id, content))

    # 3. Check relationships
    relationships = kb.get("relationships", [])
    if isinstance(relationships, list):
        for j, rel in enumerate(relationships):
            rel_prefix = f"Relationship [{j}]"

            from_id = rel.get("from")
            to_id = rel.get("to")
            rel_type = rel.get("type")

            if from_id and from_id not in seen_ids:
                errors.append(
                    f"{rel_prefix}: 'from' ID '{from_id}' does not exist in elements."
                )
            if to_id and to_id not in seen_ids:
                errors.append(
                    f"{rel_prefix}: 'to' ID '{to_id}' does not exist in elements."
                )
            if not rel_type:
                errors.append(f"{rel_prefix}: Missing 'type'.")

    return errors


def _validate_formula(element_id: str, content: dict) -> list:
    """Validate formula-specific content."""
    errors = []

    if "expression_text" not in content or not content["expression_text"]:
        errors.append(
            f"Formula (id={element_id}): Missing 'expression_text' in content."
        )

    # expression_latex is recommended but not strictly required
    if "expression_latex" not in content:
        errors.append(
            f"Formula (id={element_id}): Missing 'expression_latex' in content "
            f"(recommended for reliable rendering)."
        )

    return errors


def _validate_definition(element_id: str, content: dict) -> list:
    """Validate definition-specific content."""
    errors = []

    if "definition_source" not in content or not content["definition_source"]:
        errors.append(
            f"Definition (id={element_id}): Missing 'definition_source' in content."
        )

    if "definition_simplified" not in content or not content["definition_simplified"]:
        errors.append(
            f"Definition (id={element_id}): Missing 'definition_simplified' in content."
        )

    if "term" not in content or not content["term"]:
        errors.append(
            f"Definition (id={element_id}): Missing 'term' in content."
        )

    return errors


def _validate_concept(element_id: str, content: dict) -> list:
    """Validate concept-specific content."""
    errors = []

    if "name" not in content or not content["name"]:
        errors.append(
            f"Concept (id={element_id}): Missing 'name' in content."
        )

    return errors
