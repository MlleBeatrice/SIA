"""
Character Consistency Hardening Tests — F-09, F-10.

Covers:
- F-09: every character has a canonical visual DNA and a stable seed;
        the DNA is injected identically into every panel prompt;
        the same character yields the same stable seed.
- F-10: there is a single source of truth for image prompts — the
        storyboard engine and image engine produce the SAME prompt.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.characters import (
    CHARACTER_BIBLE,
    get_visual_dna,
    get_stable_seed,
)
from app.engines.image_engine.prompt_builder import (
    build_image_prompt,
    select_panel_seed,
)
from app.engines.storyboard_engine.engine import StoryboardEngine
from app.providers.llm.base import LLMProvider


class _DummyLLM(LLMProvider):
    def generate(self, system_prompt, user_prompt):
        return ""

    def structured_generate(self, system_prompt, user_prompt):
        return {}


PANEL_A = {
    "id": "panel_001",
    "visual_description": "A student explaining at the blackboard",
    "characters": [{"character_id": "char_001", "expression": "curious", "pose": "raising hand"}],
    "background": "classroom",
    "shot_type": "medium",
    "camera_angle": "eye_level",
}

PANEL_B = {
    "id": "panel_002",
    "visual_description": "Later, walking in the corridor",
    "characters": [{"character_id": "char_001", "expression": "happy", "pose": "walking"}],
    "background": "corridor",
    "shot_type": "wide",
    "camera_angle": "low_angle",
}


# ============================================================
# F-09: DNA present for all characters
# ============================================================

def test_all_characters_have_visual_dna():
    for cid in CHARACTER_BIBLE:
        dna = get_visual_dna(cid)
        assert dna, f"{cid} has no visual DNA"
        assert len(dna) > 20


def test_all_characters_have_stable_seed():
    seeds = []
    for cid in CHARACTER_BIBLE:
        seed = get_stable_seed(cid)
        assert isinstance(seed, int), f"{cid} has no stable seed"
        seeds.append(seed)
    # Seeds must be unique per character.
    assert len(seeds) == len(set(seeds))


def test_dna_fallback_when_missing():
    bible = {"charX": {"name": "Test", "appearance": {"physical": "tall", "clothing": "coat"}}}
    dna = get_visual_dna("charX", bible)
    assert "Test" in dna and "tall" in dna


# ============================================================
# F-09: DNA injected identically across panels
# ============================================================

def test_same_dna_injected_in_every_panel():
    dna = get_visual_dna("char_001")
    prompt_a = build_image_prompt(PANEL_A)
    prompt_b = build_image_prompt(PANEL_B)
    # The canonical DNA string appears verbatim in both prompts.
    assert dna in prompt_a
    assert dna in prompt_b


def test_expression_and_pose_vary_but_dna_stable():
    prompt_a = build_image_prompt(PANEL_A)
    prompt_b = build_image_prompt(PANEL_B)
    assert "curious expression" in prompt_a
    assert "happy expression" in prompt_b
    # DNA identical part shared.
    assert get_visual_dna("char_001") in prompt_a
    assert get_visual_dna("char_001") in prompt_b


def test_stable_seed_selected_from_panel():
    seed = select_panel_seed(PANEL_A)
    assert seed == get_stable_seed("char_001")


def test_seed_none_when_no_characters():
    panel = {"id": "p", "visual_description": "empty room", "characters": []}
    assert select_panel_seed(panel) is None


# ============================================================
# F-10: single source of truth for prompts
# ============================================================

def test_storyboard_and_image_engine_produce_same_prompt():
    engine = StoryboardEngine(_DummyLLM())
    # storyboard's builder now delegates to the image engine builder.
    sb_prompt = engine._build_image_prompt(PANEL_A)
    img_prompt = build_image_prompt(PANEL_A, CHARACTER_BIBLE)
    assert sb_prompt == img_prompt


def test_prompt_contains_no_pedagogical_text():
    # The image prompt must never carry formulas/definitions.
    prompt = build_image_prompt(PANEL_A)
    assert "F = m" not in prompt
    assert "=" not in prompt  # no equations at all in a visual prompt


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
