"""
Tests for the Story Engine (P0-B / Tâche 2.1).

20 tests covering:
1-3.   Valid KnowledgeBase → valid Scenario, schema conformance
4-5.   Knowledge refs validation
6-7.   Character refs validation
8-9.   Critical/high coverage
10-11. Formula preservation
12.    Definition preservation
13.    Coverage matrix correctness
14.    MockLLMProvider works without API
15-16. Invalid LLM output handling
17.    Empty KnowledgeBase handling
18.    Invalid character handling
19.    Invalid knowledge_ref handling
20.    Non-regression with test_physics_kb.json
"""

import sys
import json
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.llm.base import LLMProvider
from app.engines.story_engine.engine import StoryEngine
from app.engines.story_engine.validator import validate_scenario, build_coverage_matrix
from app.engines.story_engine.exceptions import (
    StoryEngineError,
    ScenarioValidationError,
    CoverageError,
)
from app.characters import CHARACTER_BIBLE, get_all_character_ids


# ============================================================
# Mock LLM Provider
# ============================================================

class MockLLMProvider(LLMProvider):
    """Mock LLM that returns pre-defined responses."""

    def __init__(self, response: dict = None):
        self._response = response

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps(self._response)

    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        if self._response is None:
            raise ValueError("Mock LLM returned None")
        return self._response


# ============================================================
# Test KnowledgeBase (based on real P0-A output)
# ============================================================

TEST_KNOWLEDGE_BASE = {
    "metadata": {"source_file": "test_physics.pdf", "title": "Les Lois de Newton", "extraction_date": "2026-08-20"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "high", "content": {"name": "Mécanique newtonienne", "description": "Fondement de la physique classique."}, "provenance": {"page": 1, "position": {}, "original_text": "..."}},
        {"id": "ke_002", "type": "definition", "importance": "high", "content": {"term": "Force", "definition_source": "Une force est une interaction entre deux objets.", "definition_simplified": "Interaction modifiant le mouvement.", "key_terms": ["interaction"]}, "provenance": {"page": 1, "position": {}, "original_text": "..."}},
        {"id": "ke_003", "type": "concept", "importance": "high", "content": {"name": "Principe d'inertie", "description": "Un corps reste en repos sans force."}, "provenance": {"page": 2, "position": {}, "original_text": "..."}},
        {"id": "ke_004", "type": "concept", "importance": "high", "content": {"name": "Deuxième loi de Newton", "description": "F = ma."}, "provenance": {"page": 2, "position": {}, "original_text": "..."}},
        {"id": "ke_005", "type": "formula", "importance": "critical", "content": {"expression_text": "F = m × a", "expression_latex": "F = m \\times a", "variables": [{"symbol": "F", "name": "Force", "unit": "N", "meaning": "Force"}], "conditions": "Référentiel galiléen", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "F = m × a"}},
        {"id": "ke_006", "type": "formula", "importance": "critical", "content": {"expression_text": "P = m × g", "expression_latex": "P = m \\times g", "variables": [{"symbol": "P", "name": "Poids", "unit": "N", "meaning": "Poids"}], "conditions": "g ≈ 9,81", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "P = m × g"}},
        {"id": "ke_007", "type": "example", "importance": "medium", "content": {"description": "Calcul du poids", "steps": ["P = 5 × 9,81 = 49,05 N"], "result": "49,05 N"}, "provenance": {"page": 4, "position": {}, "original_text": "..."}},
    ],
    "relationships": [
        {"from": "ke_004", "to": "ke_005", "type": "explains"},
        {"from": "ke_007", "to": "ke_006", "type": "example_of"},
    ]
}

# Valid Scenario mock response (what LLM would return)
VALID_SCENARIO_RESPONSE = {
    "title": "Les Forces de Newton",
    "characters_used": ["char_001", "char_002", "char_005"],
    "scenes": [
        {
            "id": "scene_001",
            "description": "Amara découvre le concept de force",
            "dialogues": [
                {"character_id": "char_001", "text": "Professeur, qu'est-ce qu'une force exactement ?", "emotion": "curious"},
                {"character_id": "char_002", "text": "Une force est une interaction entre deux objets qui peut modifier l'état de mouvement.", "emotion": "encouraging"}
            ],
            "narration": "Dans la salle de classe, Amara lève la main.",
            "knowledge_refs": ["ke_001", "ke_002"],
            "presentation_forms": {"ke_001": "dialogue", "ke_002": "definition_display"}
        },
        {
            "id": "scene_002",
            "description": "Le principe d'inertie",
            "dialogues": [
                {"character_id": "char_002", "text": "Sans force, un objet reste en repos ou en mouvement uniforme.", "emotion": "confident"},
                {"character_id": "char_001", "text": "Comme une balle qui roule sur un sol parfaitement lisse ?", "emotion": "excited"}
            ],
            "narration": "",
            "knowledge_refs": ["ke_003"],
            "presentation_forms": {"ke_003": "dialogue"}
        },
        {
            "id": "scene_003",
            "description": "La deuxième loi et la formule F = m × a",
            "dialogues": [
                {"character_id": "char_002", "text": "La deuxième loi de Newton nous dit que F = m × a.", "emotion": "confident"},
                {"character_id": "char_005", "text": "Vérifions les unités : Newton = kilogramme × mètre par seconde carrée.", "emotion": "thoughtful"}
            ],
            "narration": "Le professeur écrit la formule au tableau.",
            "knowledge_refs": ["ke_004", "ke_005"],
            "presentation_forms": {"ke_004": "dialogue", "ke_005": "formula_display"}
        },
        {
            "id": "scene_004",
            "description": "Le poids et la formule P = m × g",
            "dialogues": [
                {"character_id": "char_002", "text": "Le poids est la force gravitationnelle : P = m × g.", "emotion": "encouraging"},
                {"character_id": "char_005", "text": "Avec g ≈ 9,81 m/s² sur Terre.", "emotion": "confident"}
            ],
            "narration": "",
            "knowledge_refs": ["ke_006"],
            "presentation_forms": {"ke_006": "formula_display"}
        },
        {
            "id": "scene_005",
            "description": "Exemple de calcul du poids",
            "dialogues": [
                {"character_id": "char_001", "text": "Si un objet fait 5 kg, son poids est P = 5 × 9,81 = 49,05 N !", "emotion": "excited"},
                {"character_id": "char_005", "text": "Exact. 49,05 Newton.", "emotion": "proud"}
            ],
            "narration": "Amara résout l'exercice au tableau.",
            "knowledge_refs": ["ke_007"],
            "presentation_forms": {"ke_007": "dialogue"}
        }
    ]
}


# ============================================================
# TESTS
# ============================================================

# TEST 1: Valid KnowledgeBase → valid Scenario
def test_valid_knowledge_base_produces_scenario():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    assert "title" in scenario
    assert "scenes" in scenario
    assert "characters_used" in scenario
    assert "coverage_matrix" in scenario
    assert len(scenario["scenes"]) > 0


# TEST 2: Scenario schema conformance
def test_scenario_schema():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    for scene in scenario["scenes"]:
        assert "id" in scene
        assert "knowledge_refs" in scene
        assert "dialogues" in scene
        assert isinstance(scene["dialogues"], list)


# TEST 3: Scene IDs are unique
def test_scene_ids_unique():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    ids = [s["id"] for s in scenario["scenes"]]
    assert len(ids) == len(set(ids))


# TEST 4: All knowledge_refs exist in KnowledgeBase
def test_knowledge_refs_exist():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    kb_ids = {e["id"] for e in TEST_KNOWLEDGE_BASE["knowledge_elements"]}
    for scene in scenario["scenes"]:
        for ref in scene["knowledge_refs"]:
            assert ref in kb_ids, f"knowledge_ref '{ref}' not in KnowledgeBase"


# TEST 5: Invalid knowledge_ref detected
def test_invalid_knowledge_ref_detected():
    bad_response = json.loads(json.dumps(VALID_SCENARIO_RESPONSE))
    bad_response["scenes"][0]["knowledge_refs"] = ["ke_999"]  # doesn't exist
    engine = StoryEngine(MockLLMProvider(bad_response))
    with pytest.raises(ScenarioValidationError):
        engine.process(TEST_KNOWLEDGE_BASE)


# TEST 6: All characters exist in Character Bible
def test_characters_exist():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    valid_chars = set(CHARACTER_BIBLE.keys())
    for char_id in scenario["characters_used"]:
        assert char_id in valid_chars


# TEST 7: Invalid character detected
def test_invalid_character_detected():
    bad_response = json.loads(json.dumps(VALID_SCENARIO_RESPONSE))
    bad_response["characters_used"] = ["char_999"]
    bad_response["scenes"][0]["dialogues"][0]["character_id"] = "char_999"
    engine = StoryEngine(MockLLMProvider(bad_response))
    with pytest.raises(ScenarioValidationError):
        engine.process(TEST_KNOWLEDGE_BASE)


# TEST 8: All critical elements covered
def test_critical_elements_covered():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    covered = set()
    for scene in scenario["scenes"]:
        covered.update(scene["knowledge_refs"])
    critical = [e["id"] for e in TEST_KNOWLEDGE_BASE["knowledge_elements"] if e["importance"] == "critical"]
    for cid in critical:
        assert cid in covered, f"Critical element '{cid}' not covered"


# TEST 9: All high elements covered
def test_high_elements_covered():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    covered = set()
    for scene in scenario["scenes"]:
        covered.update(scene["knowledge_refs"])
    high = [e["id"] for e in TEST_KNOWLEDGE_BASE["knowledge_elements"] if e["importance"] == "high"]
    for hid in high:
        assert hid in covered, f"High element '{hid}' not covered"


# TEST 10: Critical formula referenced in scenario
def test_formula_referenced():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    covered = set()
    for scene in scenario["scenes"]:
        covered.update(scene["knowledge_refs"])
    assert "ke_005" in covered  # F = m × a
    assert "ke_006" in covered  # P = m × g


# TEST 11: Formula not modified in KnowledgeBase (regression)
def test_formula_not_modified():
    """Ensure the KnowledgeBase formulas remain unchanged after Story Engine."""
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    engine.process(TEST_KNOWLEDGE_BASE)
    # KnowledgeBase should not be mutated
    f1 = TEST_KNOWLEDGE_BASE["knowledge_elements"][4]
    assert f1["content"]["expression_text"] == "F = m × a"
    f2 = TEST_KNOWLEDGE_BASE["knowledge_elements"][5]
    assert f2["content"]["expression_text"] == "P = m × g"


# TEST 12: Definition preserved
def test_definition_preserved():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    covered = set()
    for scene in scenario["scenes"]:
        covered.update(scene["knowledge_refs"])
    assert "ke_002" in covered  # Force definition


# TEST 13: Coverage matrix correctly computed
def test_coverage_matrix_correct():
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    matrix = scenario["coverage_matrix"]
    # ke_005 should appear in scene_003
    assert "ke_005" in matrix
    assert "scene_003" in matrix["ke_005"]


# TEST 14: Mock provider works without API
def test_mock_works_without_api():
    import os
    saved = {}
    for key in ["OPENAI_API_KEY", "IMOLE_API_KEY"]:
        if key in os.environ:
            saved[key] = os.environ.pop(key)
    try:
        engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
        scenario = engine.process(TEST_KNOWLEDGE_BASE)
        assert len(scenario["scenes"]) > 0
    finally:
        os.environ.update(saved)


# TEST 15: Invalid JSON from LLM
def test_invalid_json_from_llm():
    class BadLLM(LLMProvider):
        def generate(self, s, u): return ""
        def structured_generate(self, s, u):
            raise ValueError("Invalid JSON")

    engine = StoryEngine(BadLLM())
    with pytest.raises(ValueError):
        engine.process(TEST_KNOWLEDGE_BASE)


# TEST 16: Empty scenario from LLM
def test_empty_scenario_rejected():
    empty_response = {"title": "Empty", "characters_used": [], "scenes": []}
    engine = StoryEngine(MockLLMProvider(empty_response))
    with pytest.raises(ScenarioValidationError):
        engine.process(TEST_KNOWLEDGE_BASE)


# TEST 17: Empty KnowledgeBase rejected
def test_empty_knowledge_base_rejected():
    empty_kb = {"metadata": {}, "educational_profile": {}, "knowledge_elements": [], "relationships": []}
    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    with pytest.raises(StoryEngineError):
        engine.process(empty_kb)


# TEST 18: Scenario with invalid character in dialogue
def test_invalid_character_in_dialogue():
    bad = json.loads(json.dumps(VALID_SCENARIO_RESPONSE))
    bad["scenes"][0]["dialogues"].append({"character_id": "char_BAD", "text": "Bonjour", "emotion": "neutral"})
    engine = StoryEngine(MockLLMProvider(bad))
    with pytest.raises(ScenarioValidationError):
        engine.process(TEST_KNOWLEDGE_BASE)


# TEST 19: Missing coverage of critical element
def test_missing_critical_coverage():
    bad = json.loads(json.dumps(VALID_SCENARIO_RESPONSE))
    # Remove ke_005 from all scenes
    for scene in bad["scenes"]:
        scene["knowledge_refs"] = [r for r in scene["knowledge_refs"] if r != "ke_005"]
    engine = StoryEngine(MockLLMProvider(bad))
    with pytest.raises(ScenarioValidationError):
        engine.process(TEST_KNOWLEDGE_BASE)


# TEST 20: Test with real P0-A KnowledgeBase file
def test_with_real_knowledge_base():
    """Verify Story Engine can process the actual P0-A output."""
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    if not kb_path.exists():
        pytest.skip("test_physics_kb.json not found")

    with open(kb_path, "r", encoding="utf-8") as f:
        real_kb = json.load(f)

    engine = StoryEngine(MockLLMProvider(VALID_SCENARIO_RESPONSE))
    scenario = engine.process(real_kb)

    assert len(scenario["scenes"]) > 0
    assert len(scenario["coverage_matrix"]) > 0

    # Critical formulas must be covered
    covered = set()
    for scene in scenario["scenes"]:
        covered.update(scene["knowledge_refs"])
    critical = [e["id"] for e in real_kb["knowledge_elements"] if e["importance"] == "critical"]
    for cid in critical:
        assert cid in covered


# ============================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
