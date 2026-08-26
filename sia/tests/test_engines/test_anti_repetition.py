"""
Anti-Repetition Hardening Tests — F-08.

A formula/definition must NOT be reprinted verbatim on every panel.
Each occurrence gets a narrative role:
- first_exposure / final_recap → full text rendered
- reinforcement                → short reference only

Invariant preserved: at least one FULL, verbatim exposure of every
critical formula/definition remains in the storyboard text elements.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.engines.storyboard_engine.engine import StoryboardEngine
from app.providers.llm.base import LLMProvider


class _DummyLLM(LLMProvider):
    def generate(self, system_prompt, user_prompt):
        return ""

    def structured_generate(self, system_prompt, user_prompt):
        return {}


KB = {
    "metadata": {"source_file": "t.pdf", "title": "T", "extraction_date": "2026"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_005", "type": "formula", "importance": "critical",
         "content": {"expression_text": "F = m × a", "expression_latex": "F = m \\times a",
                     "variables": [], "conditions": "", "examples": []},
         "provenance": {"page": 3, "position": {}, "original_text": "F = m × a"}},
        {"id": "ke_002", "type": "definition", "importance": "high",
         "content": {"term": "Force", "definition_source": "Une interaction entre deux objets.",
                     "definition_simplified": "Une interaction entre deux objets.", "key_terms": []},
         "provenance": {"page": 1, "position": {}, "original_text": "..."}},
    ],
    "relationships": [],
}

SCENARIO = {
    "title": "T",
    "characters_used": [],
    "scenes": [{"id": "scene_001", "narration": "", "dialogues": []}],
}


def _panel(pid, refs):
    return {
        "id": pid,
        "source_scene_id": "scene_001",
        "panel_index": 0,
        "visual_description": "x",
        "characters": [],
        "background": "",
        "shot_type": "medium",
        "camera_angle": "eye_level",
        "knowledge_refs": refs,
        "text_elements": [],
    }


def _text_elements_for(pages, ke_id, ttype):
    out = []
    for page in pages:
        for panel in page["panels"]:
            for te in panel["text_elements"]:
                if te.get("source_knowledge_id") == ke_id and te["type"] == ttype:
                    out.append((panel["id"], te))
    return out


# ============================================================
# Role assignment
# ============================================================

def test_single_occurrence_is_first_exposure():
    engine = StoryboardEngine(_DummyLLM())
    pages = [{"page_number": 1, "layout": {}, "panels": [_panel("p1", ["ke_005"])]}]
    ke_map = {e["id"]: e for e in KB["knowledge_elements"]}
    roles = engine._compute_ke_narrative_roles(pages, ke_map)
    assert roles["ke_005"]["p1"] == "first_exposure"


def test_roles_first_middle_last():
    engine = StoryboardEngine(_DummyLLM())
    pages = [{"page_number": 1, "layout": {}, "panels": [
        _panel("p1", ["ke_005"]),
        _panel("p2", ["ke_005"]),
        _panel("p3", ["ke_005"]),
    ]}]
    ke_map = {e["id"]: e for e in KB["knowledge_elements"]}
    roles = engine._compute_ke_narrative_roles(pages, ke_map)
    assert roles["ke_005"]["p1"] == "first_exposure"
    assert roles["ke_005"]["p2"] == "reinforcement"
    assert roles["ke_005"]["p3"] == "final_recap"


# ============================================================
# Rendered content respects roles
# ============================================================

def test_formula_reinforcement_not_verbatim():
    engine = StoryboardEngine(_DummyLLM())
    pages = [{"page_number": 1, "layout": {}, "panels": [
        _panel("p1", ["ke_005"]),
        _panel("p2", ["ke_005"]),
        _panel("p3", ["ke_005"]),
    ]}]
    engine._attach_text_elements(pages, SCENARIO, KB)

    elems = dict(_text_elements_for(pages, "ke_005", "formula"))
    # First exposure: full verbatim formula present.
    assert elems["p1"]["content"] == "F = m × a"
    assert elems["p1"]["render_full"] is True
    # Reinforcement: full body NOT reprinted.
    assert elems["p2"]["content"] != "F = m × a"
    assert elems["p2"]["render_full"] is False
    # Final recap: full verbatim formula again (intentional recap).
    assert elems["p3"]["content"] == "F = m × a"
    assert elems["p3"]["render_full"] is True


def test_definition_reinforcement_not_verbatim():
    engine = StoryboardEngine(_DummyLLM())
    pages = [{"page_number": 1, "layout": {}, "panels": [
        _panel("p1", ["ke_002"]),
        _panel("p2", ["ke_002"]),
        _panel("p3", ["ke_002"]),
    ]}]
    engine._attach_text_elements(pages, SCENARIO, KB)
    elems = dict(_text_elements_for(pages, "ke_002", "definition"))
    # first_exposure and final_recap render the full definition...
    assert elems["p1"]["content"] == "Une interaction entre deux objets."
    assert elems["p3"]["content"] == "Une interaction entre deux objets."
    # ...but the middle reinforcement occurrence does not.
    assert elems["p2"]["content"] != "Une interaction entre deux objets."


def test_invariant_at_least_one_full_exposure():
    """Every referenced formula keeps at least one full verbatim exposure."""
    engine = StoryboardEngine(_DummyLLM())
    pages = [{"page_number": 1, "layout": {}, "panels": [
        _panel("p1", ["ke_005"]),
        _panel("p2", ["ke_005"]),
    ]}]
    engine._attach_text_elements(pages, SCENARIO, KB)
    formulas = _text_elements_for(pages, "ke_005", "formula")
    full = [te for _, te in formulas if te["render_full"]]
    assert any(te["content"] == "F = m × a" for te in full)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
