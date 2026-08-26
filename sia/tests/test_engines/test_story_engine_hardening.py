"""
P0-B Hardening Tests — Formula and Definition Preservation.

These tests verify that the Story Engine validator correctly
enforces that critical formulas appear EXACTLY in scene content,
not just as ID references.

TEST 1:  Formula referenced + exact expression present → PASS
TEST 2:  Formula referenced but exact expression absent → FAIL
TEST 3:  Formula reformulated without exact expression → FAIL
TEST 4:  Formula with spacing differences → PASS (normalization)
TEST 5:  Completely different formula → FAIL
TEST 6:  Two formulas verified individually
TEST 7:  Formula in different scene than expected but with correct ref → PASS
TEST 8:  Formula knowledge_ref inexistant → FAIL
TEST 9:  Definition referenced without term in content → FAIL
TEST 10: Real scenario with F = m × a verified exactly
TEST 11: Real scenario with P = m × g verified exactly
"""

import sys
import json
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.llm.base import LLMProvider
from app.engines.story_engine.engine import StoryEngine
from app.engines.story_engine.validator import (
    validate_scenario,
    _validate_formula_preservation,
    _validate_definition_preservation,
    _normalize_formula,
    _formula_appears_in_scenario,
)
from app.engines.story_engine.exceptions import ScenarioValidationError
from app.characters import CHARACTER_BIBLE


# ============================================================
# Mock LLM Provider
# ============================================================

class MockLLMProvider(LLMProvider):
    def __init__(self, response: dict = None):
        self._response = response

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps(self._response)

    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        if self._response is None:
            raise ValueError("Mock LLM returned None")
        return self._response


# ============================================================
# Test KnowledgeBase
# ============================================================

TEST_KB = {
    "metadata": {"source_file": "test.pdf", "title": "Test", "extraction_date": "2026-08-20"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "high",
         "content": {"name": "Test Concept", "description": "A test concept."},
         "provenance": {"page": 1, "position": {}, "original_text": "A test concept."}},
        {"id": "ke_002", "type": "formula", "importance": "critical",
         "content": {"expression_text": "F = m × a", "expression_latex": "F = m \\times a",
                     "variables": [{"symbol": "F", "name": "Force", "unit": "N", "meaning": "Force"}],
                     "conditions": "", "examples": []},
         "provenance": {"page": 2, "position": {}, "original_text": "F = m × a"}},
        {"id": "ke_003", "type": "formula", "importance": "critical",
         "content": {"expression_text": "P = m × g", "expression_latex": "P = m \\times g",
                     "variables": [{"symbol": "P", "name": "Poids", "unit": "N", "meaning": "Poids"}],
                     "conditions": "g ≈ 9,81", "examples": []},
         "provenance": {"page": 2, "position": {}, "original_text": "P = m × g"}},
        {"id": "ke_004", "type": "definition", "importance": "high",
         "content": {"term": "Force", "definition_source": "Une force est une interaction entre deux objets.",
                     "definition_simplified": "Interaction entre objets.", "key_terms": ["interaction"]},
         "provenance": {"page": 1, "position": {}, "original_text": "Une force est une interaction."}},
    ],
    "relationships": []
}


# ============================================================
# TEST 1: Formula referenced + exact expression present → PASS
# ============================================================

def test_formula_exact_present_passes():
    """A formula whose exact expression appears in scene dialogue passes."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Formule",
            "dialogues": [{"character_id": "char_001", "text": "La formule est F = m × a.", "emotion": "neutral"}],
            "narration": "Voici P = m × g aussi.",
            "knowledge_refs": ["ke_001", "ke_002", "ke_003", "ke_004"],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    assert len(errors) == 0, f"Expected no errors, got: {errors}"


# ============================================================
# TEST 2: Formula referenced but exact expression absent → FAIL
# ============================================================

def test_formula_referenced_but_absent_fails():
    """A formula referenced by ID but not present in text must fail."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Discussion",
            "dialogues": [{"character_id": "char_001", "text": "Parlons de la force.", "emotion": "neutral"}],
            "narration": "",
            "knowledge_refs": ["ke_001", "ke_002", "ke_003", "ke_004"],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    # Both formulas are missing from content
    assert len(errors) == 2
    assert any("ke_002" in e for e in errors)
    assert any("ke_003" in e for e in errors)


# ============================================================
# TEST 3: Formula reformulated without exact expression → FAIL
# ============================================================

def test_formula_reformulated_fails():
    """A natural language reformulation must NOT pass as formula preservation."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Explication",
            "dialogues": [{"character_id": "char_001",
                          "text": "La force est égale à la masse multipliée par l'accélération.",
                          "emotion": "neutral"}],
            "narration": "Le poids est le produit de la masse par la pesanteur.",
            "knowledge_refs": ["ke_001", "ke_002", "ke_003", "ke_004"],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    assert len(errors) == 2  # Neither formula appears exactly
    assert any("F = m × a" in e for e in errors)
    assert any("P = m × g" in e for e in errors)


# ============================================================
# TEST 4: Formula with spacing differences → PASS (normalization)
# ============================================================

def test_formula_spacing_differences_passes():
    """Minor spacing differences should be tolerated by normalization."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Formules",
            "dialogues": [
                {"character_id": "char_001", "text": "Nous avons F=m×a ici.", "emotion": "neutral"},
            ],
            "narration": "Et aussi P=m×g.",
            "knowledge_refs": ["ke_001", "ke_002", "ke_003", "ke_004"],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    assert len(errors) == 0, f"Expected no errors with spacing differences, got: {errors}"


# ============================================================
# TEST 5: Completely different formula → FAIL
# ============================================================

def test_completely_different_formula_fails():
    """A completely different formula expression must fail."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Mauvaise formule",
            "dialogues": [{"character_id": "char_001", "text": "E = mc² est important.", "emotion": "neutral"}],
            "narration": "La formule V = IR est utile.",
            "knowledge_refs": ["ke_001", "ke_002", "ke_003", "ke_004"],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    assert len(errors) == 2


# ============================================================
# TEST 6: Two formulas verified individually
# ============================================================

def test_two_formulas_verified_individually():
    """Each formula must be verified in its own referencing scene."""
    # Only F = m × a present, P = m × g missing
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [
            {
                "id": "scene_001",
                "description": "F = m × a expliquée",
                "dialogues": [{"character_id": "char_001", "text": "F = m × a", "emotion": "neutral"}],
                "narration": "",
                "knowledge_refs": ["ke_001", "ke_002", "ke_004"],
                "presentation_forms": {}
            },
            {
                "id": "scene_002",
                "description": "Poids sans formule exacte",
                "dialogues": [{"character_id": "char_001", "text": "Le poids dépend de la masse.", "emotion": "neutral"}],
                "narration": "",
                "knowledge_refs": ["ke_003"],
                "presentation_forms": {}
            },
        ],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    # ke_002 (F=m×a) passes, ke_003 (P=m×g) fails
    assert len(errors) == 1
    assert "ke_003" in errors[0]
    assert "P = m × g" in errors[0]


# ============================================================
# TEST 7: Formula in different scene but with correct ref → PASS
# ============================================================

def test_formula_in_different_scene_with_ref_passes():
    """Formula in a different scene than expected, but scene has the ref → PASS."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [
            {
                "id": "scene_001",
                "description": "Introduction",
                "dialogues": [{"character_id": "char_001", "text": "Bonjour", "emotion": "neutral"}],
                "narration": "",
                "knowledge_refs": ["ke_001", "ke_004"],
                "presentation_forms": {}
            },
            {
                "id": "scene_002",
                "description": "Formules combinées",
                "dialogues": [{"character_id": "char_001", "text": "Les formules sont F = m × a et P = m × g.", "emotion": "excited"}],
                "narration": "",
                "knowledge_refs": ["ke_002", "ke_003"],
                "presentation_forms": {}
            },
        ],
        "coverage_matrix": {}
    }

    errors = _validate_formula_preservation(scenario, TEST_KB)
    assert len(errors) == 0


# ============================================================
# TEST 8: Formula knowledge_ref inexistant → FAIL
# ============================================================

def test_formula_ref_inexistant_fails():
    """A non-existent knowledge_ref should fail at the refs validation level."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Test",
            "dialogues": [{"character_id": "char_001", "text": "F = m × a", "emotion": "neutral"}],
            "narration": "",
            "knowledge_refs": ["ke_999"],  # doesn't exist
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    # This should be caught by _validate_knowledge_refs
    from app.engines.story_engine.validator import _validate_knowledge_refs
    errors = _validate_knowledge_refs(scenario, TEST_KB)
    assert len(errors) >= 1
    assert "ke_999" in errors[0]


# ============================================================
# TEST 9: Definition referenced without term in content → FAIL
# ============================================================

def test_definition_without_term_in_content():
    """A definition referenced but whose term doesn't appear in scene text."""
    scenario = {
        "title": "Test",
        "characters_used": ["char_001"],
        "scenes": [{
            "id": "scene_001",
            "description": "Discussion générale",
            "dialogues": [{"character_id": "char_001", "text": "Bonjour tout le monde.", "emotion": "neutral"}],
            "narration": "Rien de pédagogique ici.",
            "knowledge_refs": ["ke_004"],  # references the Force definition
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    errors = _validate_definition_preservation(scenario, TEST_KB)
    assert len(errors) >= 1
    assert "Force" in errors[0] or "ke_004" in errors[0]


# ============================================================
# TEST 10: Real scenario — F = m × a verified exactly
# ============================================================

def test_real_scenario_fma_exact():
    """In the real mock scenario, F = m × a must appear exactly in scene content."""
    # Load real KB
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    if not kb_path.exists():
        pytest.skip("test_physics_kb.json not found")

    with open(kb_path, "r", encoding="utf-8") as f:
        real_kb = json.load(f)

    # Find F = m × a
    fma_formula = None
    for elem in real_kb["knowledge_elements"]:
        if elem["type"] == "formula" and "F = m" in elem["content"].get("expression_text", ""):
            fma_formula = elem
            break

    assert fma_formula is not None, "F = m × a not found in KnowledgeBase"

    # Create a scenario that contains it
    scenario = {
        "title": "Test",
        "characters_used": ["char_002"],
        "scenes": [{
            "id": "scene_001",
            "description": "La formule fondamentale",
            "dialogues": [{"character_id": "char_002",
                          "text": f"La deuxième loi s'exprime par {fma_formula['content']['expression_text']}.",
                          "emotion": "confident"}],
            "narration": "",
            "knowledge_refs": [fma_formula["id"]],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    # Only check formula preservation for this specific formula
    found = _formula_appears_in_scenario(
        fma_formula["content"]["expression_text"],
        fma_formula["id"],
        scenario
    )
    assert found, f"F = m × a should be found in scenario content"


# ============================================================
# TEST 11: Real scenario — P = m × g verified exactly
# ============================================================

def test_real_scenario_pmg_exact():
    """In the real mock scenario, P = m × g must appear exactly in scene content."""
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    if not kb_path.exists():
        pytest.skip("test_physics_kb.json not found")

    with open(kb_path, "r", encoding="utf-8") as f:
        real_kb = json.load(f)

    # Find P = m × g
    pmg_formula = None
    for elem in real_kb["knowledge_elements"]:
        if elem["type"] == "formula" and "P = m" in elem["content"].get("expression_text", ""):
            pmg_formula = elem
            break

    assert pmg_formula is not None, "P = m × g not found in KnowledgeBase"

    # Create a scenario containing it exactly
    scenario = {
        "title": "Test",
        "characters_used": ["char_002"],
        "scenes": [{
            "id": "scene_001",
            "description": "Le poids",
            "dialogues": [{"character_id": "char_002",
                          "text": f"Le poids se calcule avec {pmg_formula['content']['expression_text']}.",
                          "emotion": "encouraging"}],
            "narration": "",
            "knowledge_refs": [pmg_formula["id"]],
            "presentation_forms": {}
        }],
        "coverage_matrix": {}
    }

    found = _formula_appears_in_scenario(
        pmg_formula["content"]["expression_text"],
        pmg_formula["id"],
        scenario
    )
    assert found, f"P = m × g should be found in scenario content"


# ============================================================
# BONUS: Test normalization function directly
# ============================================================

def test_normalize_formula():
    """Verify normalization strategy."""
    assert _normalize_formula("F = m × a") == "F=m×a"
    assert _normalize_formula("F=m×a") == "F=m×a"
    assert _normalize_formula(" F  =  m  ×  a ") == "F=m×a"
    assert _normalize_formula("P = m × g") == "P=m×g"

    # Case sensitivity preserved
    assert _normalize_formula("F = m × a") != _normalize_formula("f = m × a")


# ============================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
