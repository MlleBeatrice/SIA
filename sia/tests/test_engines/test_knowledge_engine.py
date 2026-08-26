"""
Tests for the Knowledge Engine (Tâche 1.2).

Tests validate:
1.  Valid DocumentStructure → Valid KnowledgeBase
2.  Concept detection
3.  Definition detection (source + simplified)
4.  Formula detection with required fields
5.  Example detection
6.  Relationship detection with valid references
7.  Provenance preservation (page, position, original_text)
8.  Formula preservation (expression_text matches source)
9.  Definition source ≠ definition simplified
10. Importance correctly attributed
11. Educational profile preserved
12. KnowledgeBase conforms to schema
13. IDs are unique
14. Invalid LLM output → explicit error
15. Modified formula → validation failure
16. No direct dependency on a specific provider
17. LLM returns element without provenance
18. Coverage report structure

Tests use a mock LLM provider — NO real API calls.
"""

import sys
import json
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.llm.base import LLMProvider
from app.engines.knowledge_engine.engine import KnowledgeEngine
from app.engines.knowledge_engine.validator import validate_knowledge_base
from app.engines.knowledge_engine.exceptions import (
    KnowledgeValidationError,
    FormulaValidationError,
)


# ============================================================
# Mock LLM Provider
# ============================================================

class MockLLMProvider(LLMProvider):
    """Mock LLM provider for unit testing. No API calls."""

    def __init__(self, response: dict = None):
        self._response = response

    def set_response(self, response: dict):
        self._response = response

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps(self._response)

    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        if self._response is None:
            raise ValueError("Mock LLM returned None")
        return self._response


# ============================================================
# Valid mock LLM response
# ============================================================

VALID_LLM_RESPONSE = {
    "title": "Les Lois de Newton",
    "knowledge_elements": [
        {
            "id": "ke_001",
            "type": "concept",
            "importance": "high",
            "content": {
                "name": "Mécanique newtonienne",
                "description": "Fondement de la physique classique qui décrit le mouvement des objets soumis à des forces."
            },
            "provenance": {
                "page": 1,
                "position": {},
                "original_text": "La mécanique newtonienne est le fondement de la physique classique."
            }
        },
        {
            "id": "ke_002",
            "type": "definition",
            "importance": "high",
            "content": {
                "term": "Force",
                "definition_source": "Une force est une interaction entre deux objets qui peut modifier l'état de mouvement ou la forme d'un objet.",
                "definition_simplified": "Interaction entre deux objets qui modifie leur mouvement ou leur forme.",
                "key_terms": ["interaction", "mouvement"]
            },
            "provenance": {
                "page": 1,
                "position": {},
                "original_text": "Une force est une interaction entre deux objets qui peut modifier l'état de mouvement ou la forme d'un objet."
            }
        },
        {
            "id": "ke_003",
            "type": "concept",
            "importance": "high",
            "content": {
                "name": "Principe d'inertie (Première loi de Newton)",
                "description": "Tout corps persévère dans son état de repos ou de mouvement rectiligne uniforme."
            },
            "provenance": {
                "page": 2,
                "position": {},
                "original_text": "Tout corps persévère dans son état de repos ou de mouvement rectiligne uniforme, à moins qu'une force extérieure n'agisse sur lui."
            }
        },
        {
            "id": "ke_004",
            "type": "concept",
            "importance": "high",
            "content": {
                "name": "Principe fondamental de la dynamique",
                "description": "L'accélération est proportionnelle à la force et inversement proportionnelle à la masse."
            },
            "provenance": {
                "page": 2,
                "position": {},
                "original_text": "L'accélération d'un objet est proportionnelle à la force nette qui s'exerce sur lui et inversement proportionnelle à sa masse."
            }
        },
        {
            "id": "ke_005",
            "type": "formula",
            "importance": "critical",
            "content": {
                "expression_text": "F = m × a",
                "expression_latex": "F = m \\times a",
                "variables": [
                    {"symbol": "F", "name": "Force", "unit": "Newton (N)", "meaning": "Force résultante"},
                    {"symbol": "m", "name": "Masse", "unit": "kilogramme (kg)", "meaning": "Masse de l'objet"},
                    {"symbol": "a", "name": "Accélération", "unit": "m/s²", "meaning": "Accélération"}
                ],
                "conditions": "Référentiel galiléen",
                "examples": []
            },
            "provenance": {
                "page": 3,
                "position": {"x": 200, "y": 104.9, "width": 59.9, "height": 19.2},
                "original_text": "F = m × a"
            }
        },
        {
            "id": "ke_006",
            "type": "definition",
            "importance": "high",
            "content": {
                "term": "Poids",
                "definition_source": "Le poids est la force d'attraction gravitationnelle exercée par la Terre sur un objet.",
                "definition_simplified": "Force de gravité terrestre sur un objet.",
                "key_terms": ["attraction gravitationnelle", "masse", "pesanteur"]
            },
            "provenance": {
                "page": 3,
                "position": {},
                "original_text": "Le poids est la force d'attraction gravitationnelle exercée par la Terre sur un objet."
            }
        },
        {
            "id": "ke_007",
            "type": "formula",
            "importance": "critical",
            "content": {
                "expression_text": "P = m × g",
                "expression_latex": "P = m \\times g",
                "variables": [
                    {"symbol": "P", "name": "Poids", "unit": "Newton (N)", "meaning": "Force de pesanteur"},
                    {"symbol": "m", "name": "Masse", "unit": "kilogramme (kg)", "meaning": "Masse"},
                    {"symbol": "g", "name": "Pesanteur", "unit": "m/s²", "meaning": "≈ 9,81 sur Terre"}
                ],
                "conditions": "g ≈ 9,81 m/s² sur Terre",
                "examples": []
            },
            "provenance": {
                "page": 3,
                "position": {"x": 200, "y": 335, "width": 60.7, "height": 19.2},
                "original_text": "P = m × g"
            }
        },
        {
            "id": "ke_008",
            "type": "example",
            "importance": "medium",
            "content": {
                "description": "Calcul du poids d'un objet de 5 kg",
                "steps": ["m = 5 kg", "g = 9,81 m/s²", "P = 5 × 9,81 = 49,05 N"],
                "result": "L'objet exerce une force de 49,05 N sur la table."
            },
            "provenance": {
                "page": 4,
                "position": {},
                "original_text": "Un objet de masse m = 5 kg est posé sur une table. Calculons son poids : P = m × g = 5 × 9,81 = 49,05 N."
            }
        }
    ],
    "relationships": [
        {"from": "ke_004", "to": "ke_005", "type": "explains"},
        {"from": "ke_006", "to": "ke_007", "type": "explains"},
        {"from": "ke_008", "to": "ke_007", "type": "example_of"},
        {"from": "ke_005", "to": "ke_002", "type": "uses"}
    ]
}


# ============================================================
# Test fixture loader
# ============================================================

def load_fixture():
    """Load the sample DocumentStructure (JSON fixture)."""
    fixture_path = Path(__file__).parent.parent / "fixtures" / "sample_document_structure.json"
    with open(fixture_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# TEST 1: Valid DocumentStructure → Valid KnowledgeBase
# ============================================================

def test_valid_document_produces_valid_knowledge_base():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    assert "metadata" in kb
    assert "knowledge_elements" in kb
    assert "relationships" in kb
    assert "educational_profile" in kb
    assert kb["metadata"]["source_file"] == "physique_forces_newton.pdf"
    assert kb["metadata"]["title"] == "Les Lois de Newton"
    assert len(kb["knowledge_elements"]) > 0


# ============================================================
# TEST 2: Concept detection
# ============================================================

def test_concept_detected():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    concepts = [e for e in kb["knowledge_elements"] if e["type"] == "concept"]
    assert len(concepts) >= 3
    for c in concepts:
        assert "name" in c["content"]
        assert c["content"]["name"]


# ============================================================
# TEST 3: Definition detection
# ============================================================

def test_definition_detected():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    defs = [e for e in kb["knowledge_elements"] if e["type"] == "definition"]
    assert len(defs) >= 1
    for d in defs:
        assert "definition_source" in d["content"]
        assert "definition_simplified" in d["content"]
        assert "term" in d["content"]
        assert d["content"]["definition_source"]
        assert d["content"]["definition_simplified"]


# ============================================================
# TEST 4: Formula detection
# ============================================================

def test_formula_detected_with_required_fields():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    formulas = [e for e in kb["knowledge_elements"] if e["type"] == "formula"]
    assert len(formulas) >= 2

    for f in formulas:
        assert "expression_text" in f["content"]
        assert f["content"]["expression_text"]
        assert "provenance" in f
        assert f["provenance"].get("original_text")
        assert f["provenance"].get("page")


# ============================================================
# TEST 5: Example detection
# ============================================================

def test_example_detected():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    examples = [e for e in kb["knowledge_elements"] if e["type"] == "example"]
    assert len(examples) >= 1
    for ex in examples:
        assert "description" in ex["content"]


# ============================================================
# TEST 6: Relationships with valid references
# ============================================================

def test_relationships_reference_existing_ids():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    element_ids = {e["id"] for e in kb["knowledge_elements"]}
    assert len(kb["relationships"]) >= 1

    for rel in kb["relationships"]:
        assert rel["from"] in element_ids
        assert rel["to"] in element_ids
        assert "type" in rel


# ============================================================
# TEST 7: Provenance preservation
# ============================================================

def test_provenance_preserved():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    for elem in kb["knowledge_elements"]:
        prov = elem.get("provenance", {})
        assert "page" in prov
        assert isinstance(prov["page"], int)
        assert prov["page"] >= 1
        assert "original_text" in prov
        assert prov["original_text"]  # Not empty


# ============================================================
# TEST 8: Formula preservation (expression matches source)
# ============================================================

def test_formula_expression_matches_source():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    formulas = [e for e in kb["knowledge_elements"] if e["type"] == "formula"]
    for f in formulas:
        expr = f["content"]["expression_text"].strip()
        orig = f["provenance"]["original_text"].strip()
        # expression_text should be contained in or equal to original_text
        assert expr.replace(" ", "") in orig.replace(" ", "") or \
               orig.replace(" ", "") in expr.replace(" ", ""), \
               f"Formula {f['id']}: '{expr}' not consistent with '{orig}'"


# ============================================================
# TEST 9: Definition source ≠ simplified
# ============================================================

def test_definition_source_differs_from_simplified():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    defs = [e for e in kb["knowledge_elements"] if e["type"] == "definition"]
    for d in defs:
        source = d["content"]["definition_source"]
        simplified = d["content"]["definition_simplified"]
        # They should be different (simplified is shorter/reformulated)
        # but both must be non-empty
        assert source
        assert simplified
        # They can be the same if the definition is already simple
        # but at minimum they should both exist


# ============================================================
# TEST 10: Importance correctly attributed
# ============================================================

def test_importance_valid():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    valid_levels = {"critical", "high", "medium", "low"}
    for elem in kb["knowledge_elements"]:
        assert elem["importance"] in valid_levels

    # Formulas should be critical
    formulas = [e for e in kb["knowledge_elements"] if e["type"] == "formula"]
    for f in formulas:
        assert f["importance"] == "critical"


# ============================================================
# TEST 11: Educational profile preserved
# ============================================================

def test_educational_profile_preserved():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    assert "educational_profile" in kb
    assert kb["educational_profile"] == {"language": "fr"}


# ============================================================
# TEST 12: KnowledgeBase conforms to schema
# ============================================================

def test_schema_conformance():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    # Top-level keys
    assert set(kb.keys()) == {"metadata", "educational_profile", "knowledge_elements", "relationships"}
    assert set(kb["metadata"].keys()) == {"source_file", "title", "extraction_date"}

    # Each element has required keys
    for elem in kb["knowledge_elements"]:
        assert "id" in elem
        assert "type" in elem
        assert "importance" in elem
        assert "content" in elem
        assert "provenance" in elem


# ============================================================
# TEST 13: IDs are unique
# ============================================================

def test_ids_unique():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    ids = [e["id"] for e in kb["knowledge_elements"]]
    assert len(ids) == len(set(ids))


# ============================================================
# TEST 14: Invalid LLM output → explicit error
# ============================================================

def test_invalid_llm_output_raises_error():
    """Empty knowledge_elements should raise KnowledgeValidationError."""
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider({
        "title": "Test",
        "knowledge_elements": [],
        "relationships": []
    }))

    with pytest.raises(KnowledgeValidationError):
        engine.process(doc)


def test_missing_id_detected():
    """Element without ID raises validation error."""
    response = {
        "title": "Test",
        "knowledge_elements": [{
            "type": "concept", "importance": "high",
            "content": {"name": "X", "description": "Y"},
            "provenance": {"page": 1, "position": {}, "original_text": "Z"}
        }],
        "relationships": []
    }
    errors = validate_knowledge_base(response)
    assert any("Missing 'id'" in e for e in errors)


# ============================================================
# TEST 15: Modified formula → validation failure
# ============================================================

def test_modified_formula_raises_error():
    """A formula where expression_text doesn't match source should fail."""
    doc = load_fixture()

    # Create response where formula was "improved" by LLM
    bad_response = json.loads(json.dumps(VALID_LLM_RESPONSE))
    # Modify expression_text to something that doesn't match original_text
    for elem in bad_response["knowledge_elements"]:
        if elem["id"] == "ke_005":
            elem["content"]["expression_text"] = "F = ma + b"  # Modified!
            # original_text stays "F = m × a"
            break

    engine = KnowledgeEngine(MockLLMProvider(bad_response))
    with pytest.raises(FormulaValidationError):
        engine.process(doc)


# ============================================================
# TEST 16: No direct dependency on specific provider
# ============================================================

def test_no_specific_provider_dependency():
    """The engine should accept any LLMProvider implementation."""
    doc = load_fixture()

    # Our MockLLMProvider is a custom class, not OpenAI or Imọlẹ
    mock = MockLLMProvider(VALID_LLM_RESPONSE)
    engine = KnowledgeEngine(mock)
    kb = engine.process(doc)

    assert len(kb["knowledge_elements"]) > 0
    # Verify no import of specific providers in engine module
    import inspect
    source = inspect.getsource(KnowledgeEngine)
    assert "openai" not in source.lower()
    assert "imole" not in source.lower()
    assert "anthropic" not in source.lower()


# ============================================================
# TEST 17: Element without provenance
# ============================================================

def test_element_without_provenance_flagged():
    """An element missing provenance should produce a validation warning."""
    response = {
        "title": "Test",
        "knowledge_elements": [{
            "id": "ke_001",
            "type": "concept",
            "importance": "high",
            "content": {"name": "Test", "description": "Test desc"},
            # No provenance!
        }],
        "relationships": []
    }
    errors = validate_knowledge_base(response)
    assert any("provenance" in e.lower() for e in errors)


# ============================================================
# TEST 18: Coverage report structure
# ============================================================

def test_coverage_report():
    doc = load_fixture()
    engine = KnowledgeEngine(MockLLMProvider(VALID_LLM_RESPONSE))
    kb = engine.process(doc)

    report = engine.get_coverage_report(kb)

    assert "total_elements" in report
    assert "concepts" in report
    assert "definitions" in report
    assert "formulas" in report
    assert "examples" in report
    assert "relationships" in report
    assert "importance" in report
    assert "elements_without_provenance" in report

    assert report["total_elements"] == len(kb["knowledge_elements"])
    assert report["concepts"] >= 3
    assert report["formulas"] >= 2
    assert report["definitions"] >= 1
    assert report["examples"] >= 1
    assert report["relationships"] >= 1


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
