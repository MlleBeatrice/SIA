"""
Tests for the Storyboard Engine (P0-B / Tâche 2.2).

23 tests covering schema, references, coverage, formulas, prompts,
continuity, ordering, and regression.
"""

import sys
import json
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.llm.base import LLMProvider
from app.engines.storyboard_engine.engine import StoryboardEngine
from app.engines.storyboard_engine.validator import (
    validate_storyboard,
    build_coverage_matrix,
)
from app.engines.storyboard_engine.exceptions import (
    StoryboardEngineError,
    StoryboardValidationError,
)
from app.characters import CHARACTER_BIBLE


# ============================================================
# Mock LLM
# ============================================================

class MockLLMProvider(LLMProvider):
    def __init__(self, response: dict = None):
        self._response = response

    def generate(self, s, u):
        return json.dumps(self._response)

    def structured_generate(self, s, u):
        if self._response is None:
            raise ValueError("Mock returned None")
        return self._response


# ============================================================
# Test data
# ============================================================

TEST_KB = {
    "metadata": {"source_file": "test.pdf", "title": "Newton", "extraction_date": "2026-08-20"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "high", "content": {"name": "Mécanique", "description": "..."}, "provenance": {"page": 1, "position": {}, "original_text": "..."}},
        {"id": "ke_002", "type": "definition", "importance": "high", "content": {"term": "Force", "definition_source": "Une force est une interaction.", "definition_simplified": "Interaction.", "key_terms": []}, "provenance": {"page": 1, "position": {}, "original_text": "..."}},
        {"id": "ke_003", "type": "concept", "importance": "high", "content": {"name": "Inertie", "description": "..."}, "provenance": {"page": 2, "position": {}, "original_text": "..."}},
        {"id": "ke_004", "type": "concept", "importance": "high", "content": {"name": "2e loi", "description": "..."}, "provenance": {"page": 2, "position": {}, "original_text": "..."}},
        {"id": "ke_005", "type": "formula", "importance": "critical", "content": {"expression_text": "F = m × a", "expression_latex": "F = m \\times a", "variables": [], "conditions": "", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "F = m × a"}},
        {"id": "ke_006", "type": "formula", "importance": "critical", "content": {"expression_text": "P = m × g", "expression_latex": "P = m \\times g", "variables": [], "conditions": "", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "P = m × g"}},
        {"id": "ke_007", "type": "example", "importance": "medium", "content": {"description": "Calcul", "steps": [], "result": "49 N"}, "provenance": {"page": 4, "position": {}, "original_text": "..."}},
    ],
    "relationships": []
}

TEST_SCENARIO = {
    "title": "Les Forces",
    "characters_used": ["char_001", "char_002"],
    "scenes": [
        {"id": "scene_001", "description": "Force", "dialogues": [{"character_id": "char_001", "text": "Qu'est-ce que la force ?", "emotion": "curious"}, {"character_id": "char_002", "text": "Une force est une interaction.", "emotion": "encouraging"}], "narration": "En classe.", "knowledge_refs": ["ke_001", "ke_002"], "presentation_forms": {}},
        {"id": "scene_002", "description": "Inertie", "dialogues": [{"character_id": "char_002", "text": "Sans force, repos.", "emotion": "confident"}], "narration": "", "knowledge_refs": ["ke_003"], "presentation_forms": {}},
        {"id": "scene_003", "description": "F=ma", "dialogues": [{"character_id": "char_002", "text": "F = m × a", "emotion": "confident"}], "narration": "Au tableau.", "knowledge_refs": ["ke_004", "ke_005"], "presentation_forms": {}},
        {"id": "scene_004", "description": "Poids", "dialogues": [{"character_id": "char_002", "text": "P = m × g", "emotion": "encouraging"}], "narration": "", "knowledge_refs": ["ke_006"], "presentation_forms": {}},
        {"id": "scene_005", "description": "Exemple", "dialogues": [{"character_id": "char_001", "text": "49 N !", "emotion": "excited"}], "narration": "Calcul.", "knowledge_refs": ["ke_007"], "presentation_forms": {}},
    ],
    "coverage_matrix": {}
}

# Valid LLM storyboard response
VALID_STORYBOARD_RESPONSE = {
    "pages": [
        {
            "page_number": 1,
            "layout": {"type": "grid", "columns": 2, "rows": 2, "custom": False},
            "panels": [
                {"id": "panel_001", "source_scene_id": "scene_001", "panel_index": 0, "visual_description": "Young girl raising hand in classroom, curious expression", "characters": [{"character_id": "char_001", "expression": "curious", "pose": "raising hand"}], "background": "classroom with blackboard", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_001", "ke_002"]},
                {"id": "panel_002", "source_scene_id": "scene_002", "panel_index": 1, "visual_description": "Professor explaining at the board, confident", "characters": [{"character_id": "char_002", "expression": "confident", "pose": "pointing at board"}], "background": "classroom", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_003"]},
                {"id": "panel_003", "source_scene_id": "scene_003", "panel_index": 2, "visual_description": "Professor writing on blackboard, students watching", "characters": [{"character_id": "char_002", "expression": "confident", "pose": "writing on board"}, {"character_id": "char_001", "expression": "focused", "pose": "watching"}], "background": "classroom blackboard close-up", "shot_type": "close_up", "camera_angle": "eye_level", "knowledge_refs": ["ke_004", "ke_005"]},
                {"id": "panel_004", "source_scene_id": "scene_004", "panel_index": 3, "visual_description": "Professor gesturing toward diagram showing weight", "characters": [{"character_id": "char_002", "expression": "encouraging", "pose": "gesturing"}], "background": "classroom with weight diagram", "shot_type": "wide", "camera_angle": "eye_level", "knowledge_refs": ["ke_006"]},
            ]
        },
        {
            "page_number": 2,
            "layout": {"type": "grid", "columns": 1, "rows": 1, "custom": False},
            "panels": [
                {"id": "panel_005", "source_scene_id": "scene_005", "panel_index": 0, "visual_description": "Girl at blackboard solving problem, excited expression, professor smiling", "characters": [{"character_id": "char_001", "expression": "excited", "pose": "writing on board"}, {"character_id": "char_002", "expression": "proud", "pose": "arms crossed smiling"}], "background": "classroom", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_007"]},
            ]
        }
    ]
}


# ============================================================
# TESTS
# ============================================================

# 1. Valid storyboard creation
def test_valid_storyboard_creation():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    assert "pages" in sb
    assert "coverage_matrix" in sb
    assert "version" in sb
    assert len(sb["pages"]) > 0


# 2. Scene to multiple panels
def test_scene_to_panels():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    # At least some panels exist
    total = sum(len(p["panels"]) for p in sb["pages"])
    assert total >= 5


# 3. Source scene reference correct
def test_source_scene_reference():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    scene_ids = {s["id"] for s in TEST_SCENARIO["scenes"]}
    for page in sb["pages"]:
        for panel in page["panels"]:
            assert panel["source_scene_id"] in scene_ids


# 4. Character references valid
def test_character_references_valid():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    valid_chars = set(CHARACTER_BIBLE.keys())
    for page in sb["pages"]:
        for panel in page["panels"]:
            for char in panel.get("characters", []):
                assert char["character_id"] in valid_chars


# 5. Invalid character rejected
def test_invalid_character_rejected():
    bad = json.loads(json.dumps(VALID_STORYBOARD_RESPONSE))
    bad["pages"][0]["panels"][0]["characters"] = [{"character_id": "char_BAD", "expression": "neutral", "pose": "standing"}]
    engine = StoryboardEngine(MockLLMProvider(bad))
    with pytest.raises(StoryboardValidationError):
        engine.process(TEST_SCENARIO, TEST_KB)


# 6. Knowledge refs valid
def test_knowledge_refs_valid():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    kb_ids = {e["id"] for e in TEST_KB["knowledge_elements"]}
    for page in sb["pages"]:
        for panel in page["panels"]:
            for ref in panel.get("knowledge_refs", []):
                assert ref in kb_ids


# 7. Invalid knowledge ref rejected
def test_invalid_knowledge_ref_rejected():
    bad = json.loads(json.dumps(VALID_STORYBOARD_RESPONSE))
    bad["pages"][0]["panels"][0]["knowledge_refs"] = ["ke_999"]
    engine = StoryboardEngine(MockLLMProvider(bad))
    with pytest.raises(StoryboardValidationError):
        engine.process(TEST_SCENARIO, TEST_KB)


# 8. Critical/high elements preserved
def test_critical_high_preserved():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    covered = set()
    for page in sb["pages"]:
        for panel in page["panels"]:
            covered.update(panel.get("knowledge_refs", []))
    critical_high = [e["id"] for e in TEST_KB["knowledge_elements"] if e["importance"] in ("critical", "high")]
    for cid in critical_high:
        assert cid in covered, f"Critical/high '{cid}' not covered"


# 9. Critical formulas preserved
def test_critical_formulas_preserved():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    covered = set()
    for page in sb["pages"]:
        for panel in page["panels"]:
            covered.update(panel.get("knowledge_refs", []))
    assert "ke_005" in covered
    assert "ke_006" in covered


# 10. Coverage matrix correct
def test_coverage_matrix():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    matrix = sb["coverage_matrix"]
    assert "ke_005" in matrix
    assert "panel_003" in matrix["ke_005"]


# 11. Knowledge → Scene → Panel mapping
def test_knowledge_scene_panel_mapping():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    # ke_005 is in scene_003, panel should reference scene_003
    for page in sb["pages"]:
        for panel in page["panels"]:
            if "ke_005" in panel.get("knowledge_refs", []):
                assert panel["source_scene_id"] == "scene_003"


# 12. Image prompt present
def test_image_prompt_present():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    for page in sb["pages"]:
        for panel in page["panels"]:
            assert "image_prompt" in panel
            assert panel["image_prompt"]  # Not empty


# 13. Negative prompt present
def test_negative_prompt_present():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    for page in sb["pages"]:
        for panel in page["panels"]:
            assert "negative_prompt" in panel
            assert "text" in panel["negative_prompt"]
            assert "formula" in panel["negative_prompt"]


# 14. Formula NOT in image prompt
def test_formula_not_in_image_prompt():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    for page in sb["pages"]:
        for panel in page["panels"]:
            prompt = panel.get("image_prompt", "")
            # Normalized check
            assert "F=m×a" not in prompt.replace(" ", "")
            assert "P=m×g" not in prompt.replace(" ", "")


# 15. Dialogues traceable via text_elements
def test_dialogues_traceable():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    # Panel 001 should have text_elements with dialogue
    panel_001 = sb["pages"][0]["panels"][0]
    text_types = [t["type"] for t in panel_001.get("text_elements", [])]
    assert "dialogue" in text_types


# 16. Continuity — same character in consecutive panels
def test_continuity_characters():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    # char_002 (Prof Kofi) appears in multiple panels with consistent character_id
    char_002_panels = []
    for page in sb["pages"]:
        for panel in page["panels"]:
            for c in panel.get("characters", []):
                if c["character_id"] == "char_002":
                    char_002_panels.append(panel["id"])
    assert len(char_002_panels) >= 2  # Appears in multiple panels


# 17. Panel IDs unique
def test_panel_ids_unique():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    ids = []
    for page in sb["pages"]:
        for panel in page["panels"]:
            ids.append(panel["id"])
    assert len(ids) == len(set(ids))


# 18. Panel ordering preserved
def test_panel_ordering():
    engine = StoryboardEngine(MockLLMProvider(VALID_STORYBOARD_RESPONSE))
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    for page in sb["pages"]:
        for i, panel in enumerate(page["panels"]):
            assert panel["panel_index"] == i


# 19. Empty storyboard rejected
def test_empty_storyboard_rejected():
    engine = StoryboardEngine(MockLLMProvider({"pages": []}))
    with pytest.raises(StoryboardValidationError):
        engine.process(TEST_SCENARIO, TEST_KB)


# 20. Scene without panel
def test_storyboard_with_empty_page():
    bad = {"pages": [{"page_number": 1, "layout": {}, "panels": []}]}
    engine = StoryboardEngine(MockLLMProvider(bad))
    with pytest.raises(StoryboardValidationError):
        engine.process(TEST_SCENARIO, TEST_KB)


# 21. Panel without source_scene_id
def test_panel_without_source_scene():
    bad = {"pages": [{"page_number": 1, "panels": [{"id": "p1", "visual_description": "test", "characters": [], "knowledge_refs": ["ke_001", "ke_002", "ke_003", "ke_004", "ke_005", "ke_006", "ke_007"]}]}]}
    engine = StoryboardEngine(MockLLMProvider(bad))
    # Missing source_scene_id should produce validation warning but not crash
    # since _normalize assigns defaults
    sb = engine.process(TEST_SCENARIO, TEST_KB)
    # The validator flags missing source_scene_id
    errors = validate_storyboard(sb, TEST_SCENARIO, TEST_KB, CHARACTER_BIBLE)
    assert any("source_scene_id" in e for e in errors)


# 22. P0-A regression check
def test_p0a_not_regressed():
    """Ensure KnowledgeBase file still exists and is valid."""
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    assert kb_path.exists()
    with open(kb_path, "r", encoding="utf-8") as f:
        kb = json.load(f)
    assert len(kb["knowledge_elements"]) >= 7


# 23. P0-B regression check
def test_p0b_story_engine_still_works():
    """Ensure the Story Engine mock still produces valid scenarios."""
    from app.engines.story_engine.engine import StoryEngine
    from tests.test_engines.test_story_engine import VALID_SCENARIO_RESPONSE, TEST_KNOWLEDGE_BASE

    class MockLLM(LLMProvider):
        def generate(self, s, u): return ""
        def structured_generate(self, s, u): return VALID_SCENARIO_RESPONSE

    engine = StoryEngine(MockLLM())
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    assert len(scenario["scenes"]) > 0


# ============================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
