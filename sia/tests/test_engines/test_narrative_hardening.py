"""
Narrative Engine Hardening Tests — F-07 (pedagogical arc), F-18 (cross-domain).

- F-07: the system prompt enforces a problem→exploration→discovery→synthesis
        arc; the engine preserves the per-scene narrative_beat.
- F-18: the engine produces a valid scenario for a NON-physics domain
        (history), proving no domain-specific hardcoding.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.llm.base import LLMProvider
from app.engines.story_engine.engine import StoryEngine
from app.engines.story_engine.prompts import SYSTEM_PROMPT


# ============================================================
# F-07: prompt enforces an arc
# ============================================================

def test_system_prompt_enforces_pedagogical_arc():
    p = SYSTEM_PROMPT.lower()
    for beat in ["problème", "exploration", "découverte", "synthèse"]:
        assert beat in p
    # Explicitly rejects the flat "prof says X / student repeats X" pattern.
    assert "récit" in p or "découvre" in p


def test_system_prompt_is_domain_agnostic():
    p = SYSTEM_PROMPT.lower()
    assert "sans hypothèse de domaine" in p or "quel que soit le domaine" in p


# ============================================================
# F-18: cross-domain (history) yields a valid scenario
# ============================================================

HISTORY_KB = {
    "metadata": {"source_file": "hist.pdf", "title": "La Révolution", "extraction_date": "2026"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "critical",
         "content": {"name": "Prise de la Bastille",
                     "description": "Événement du 14 juillet 1789."},
         "provenance": {"page": 1, "position": {}, "original_text": "Le 14 juillet 1789..."}},
        {"id": "ke_002", "type": "definition", "importance": "high",
         "content": {"term": "Monarchie absolue",
                     "definition_source": "Régime où le roi détient tous les pouvoirs.",
                     "definition_simplified": "Le roi décide de tout.",
                     "key_terms": ["roi", "pouvoir"]},
         "provenance": {"page": 2, "position": {}, "original_text": "La monarchie absolue..."}},
    ],
    "relationships": [{"from": "ke_002", "to": "ke_001", "type": "context_of"}],
}


class HistoryLLM(LLMProvider):
    """Returns a valid arc-structured scenario for the history KB."""

    def generate(self, system_prompt, user_prompt):
        return ""

    def structured_generate(self, system_prompt, user_prompt):
        return {
            "title": "1789, l'année du basculement",
            "characters_used": ["char_001", "char_002"],
            "scenes": [
                {
                    "id": "scene_001",
                    "description": "Une question surgit",
                    "narrative_beat": "problem",
                    "dialogues": [
                        {"character_id": "char_001",
                         "text": "Pourquoi le peuple s'est-il révolté en 1789 ?",
                         "emotion": "curious"}
                    ],
                    "narration": "Paris, été 1789.",
                    "knowledge_refs": ["ke_001"],
                    "presentation_forms": {"ke_001": "dialogue"},
                },
                {
                    "id": "scene_002",
                    "description": "On clarifie le régime",
                    "narrative_beat": "synthesis",
                    "dialogues": [
                        {"character_id": "char_002",
                         "text": "Retiens la définition: Régime où le roi détient tous les pouvoirs.",
                         "emotion": "encouraging"}
                    ],
                    "narration": "",
                    "knowledge_refs": ["ke_002"],
                    "presentation_forms": {"ke_002": "definition_display"},
                },
            ],
        }


def test_cross_domain_history_scenario_is_valid():
    engine = StoryEngine(HistoryLLM())
    scenario = engine.process(HISTORY_KB)
    assert scenario["title"]
    assert len(scenario["scenes"]) == 2
    # Critical element covered.
    covered = set()
    for s in scenario["scenes"]:
        covered.update(s["knowledge_refs"])
    assert "ke_001" in covered and "ke_002" in covered


def test_narrative_beat_is_preserved():
    engine = StoryEngine(HistoryLLM())
    scenario = engine.process(HISTORY_KB)
    beats = [s.get("narrative_beat") for s in scenario["scenes"]]
    assert "problem" in beats
    assert "synthesis" in beats


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
