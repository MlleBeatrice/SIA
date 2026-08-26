"""
Data Contract: KnowledgeBase

This is the output of the Knowledge Engine.
It represents the structured pedagogical knowledge extracted from a document.
"""


# Valid types for knowledge elements
VALID_ELEMENT_TYPES = ["concept", "definition", "formula", "example", "relationship"]

# Valid importance levels
VALID_IMPORTANCE_LEVELS = ["critical", "high", "medium", "low"]

# Valid relationship types
VALID_RELATIONSHIP_TYPES = [
    "prerequisite",
    "depends_on",
    "explains",
    "example_of",
    "related_to",
    "uses",
    "consequence_of",
]


def create_knowledge_base(source_file: str, title: str,
                          knowledge_elements: list,
                          relationships: list = None,
                          educational_profile: dict = None) -> dict:
    """
    Create a valid KnowledgeBase.

    Args:
        source_file: Name of the source PDF file.
        title: Title of the document/course.
        knowledge_elements: List of knowledge elements extracted.
        relationships: List of relationships between elements.
        educational_profile: Optional educational context.

    Returns:
        A KnowledgeBase dictionary conforming to the data contract.
    """
    from datetime import datetime

    return {
        "metadata": {
            "source_file": source_file,
            "title": title,
            "extraction_date": datetime.now().isoformat()
        },
        "educational_profile": educational_profile or {},
        "knowledge_elements": knowledge_elements,
        "relationships": relationships or []
    }


def create_provenance(page: int, original_text: str,
                      position: dict = None) -> dict:
    """
    Create a provenance record for traceability.

    Args:
        page: Page number in the source PDF.
        original_text: The original text from the document.
        position: Bounding box if available.

    Returns:
        A provenance dictionary.
    """
    return {
        "page": page,
        "position": position or {},
        "original_text": original_text
    }


def create_concept(element_id: str, name: str, description: str,
                   importance: str, provenance: dict) -> dict:
    """Create a concept knowledge element."""
    return {
        "id": element_id,
        "type": "concept",
        "importance": importance,
        "content": {
            "name": name,
            "description": description
        },
        "provenance": provenance
    }


def create_definition(element_id: str, term: str, definition_source: str,
                      definition_simplified: str, key_terms: list,
                      importance: str, provenance: dict) -> dict:
    """Create a definition knowledge element."""
    return {
        "id": element_id,
        "type": "definition",
        "importance": importance,
        "content": {
            "term": term,
            "definition_source": definition_source,
            "definition_simplified": definition_simplified,
            "key_terms": key_terms
        },
        "provenance": provenance
    }


def create_formula(element_id: str, expression_text: str,
                   expression_latex: str, variables: list,
                   conditions: str, importance: str,
                   provenance: dict, examples: list = None) -> dict:
    """Create a formula knowledge element."""
    return {
        "id": element_id,
        "type": "formula",
        "importance": importance,
        "content": {
            "expression_text": expression_text,
            "expression_latex": expression_latex,
            "variables": variables,
            "conditions": conditions,
            "examples": examples or []
        },
        "provenance": provenance
    }


def create_example(element_id: str, description: str,
                   importance: str, provenance: dict,
                   steps: list = None, result: str = "") -> dict:
    """Create an example knowledge element."""
    return {
        "id": element_id,
        "type": "example",
        "importance": importance,
        "content": {
            "description": description,
            "steps": steps or [],
            "result": result
        },
        "provenance": provenance
    }


def create_relationship(from_id: str, to_id: str,
                        relationship_type: str) -> dict:
    """Create a relationship between two knowledge elements."""
    return {
        "from": from_id,
        "to": to_id,
        "type": relationship_type
    }
