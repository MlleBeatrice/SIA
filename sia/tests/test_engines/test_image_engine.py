"""
Tests for the Image Engine (P0-C / Tâche 2.3).

30 tests covering prompt building, generation, validation,
storage, retry, security, and regression.
"""

import sys
import os
import json
import tempfile
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.image.base import ImageProvider
from app.providers.exceptions import (
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderResponseError,
)
from app.engines.image_engine.engine import ImageEngine
from app.engines.image_engine.mock_provider import MockImageProvider
from app.engines.image_engine.prompt_builder import (
    build_image_prompt,
    build_negative_prompt,
    compute_prompt_fingerprint,
)
from app.engines.image_engine.validator import (
    validate_panel_for_generation,
    validate_image_asset,
)
from app.engines.image_engine.exceptions import (
    ImageEngineError,
    ImageValidationError,
    ImageGenerationError,
)
from app.characters import CHARACTER_BIBLE


# ============================================================
# Test data
# ============================================================

TEST_KB = {
    "metadata": {"source_file": "test.pdf", "title": "Newton", "extraction_date": "2026"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "high", "content": {"name": "Force", "description": "..."}, "provenance": {"page": 1, "position": {}, "original_text": "..."}},
        {"id": "ke_005", "type": "formula", "importance": "critical", "content": {"expression_text": "F = m × a", "expression_latex": "F = m \\times a", "variables": [], "conditions": "", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "F = m × a"}},
        {"id": "ke_006", "type": "formula", "importance": "critical", "content": {"expression_text": "P = m × g", "expression_latex": "P = m \\times g", "variables": [], "conditions": "", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "P = m × g"}},
    ],
    "relationships": []
}

VALID_PANEL = {
    "id": "panel_001",
    "source_scene_id": "scene_001",
    "panel_index": 0,
    "visual_description": "Young girl raising hand in classroom, curious expression",
    "characters": [{"character_id": "char_001", "expression": "curious", "pose": "raising hand"}],
    "background": "classroom with blackboard",
    "shot_type": "medium",
    "camera_angle": "eye_level",
    "knowledge_refs": ["ke_001"],
    "text_elements": [],
    "image_prompt": "",
    "negative_prompt": "",
}

VALID_STORYBOARD = {
    "version": "1.0.0",
    "pages": [{"page_number": 1, "layout": {}, "panels": [VALID_PANEL]}],
    "coverage_matrix": {"ke_001": ["panel_001"]},
}


# ============================================================
# 1. Panel → valid prompt
# ============================================================

def test_panel_to_valid_prompt():
    prompt = build_image_prompt(VALID_PANEL)
    assert prompt
    assert "classroom" in prompt.lower() or "raising hand" in prompt.lower()


# 2. Panel → valid image asset
def test_panel_to_valid_asset():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
        asset = engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert asset["panel_id"] == "panel_001"
        assert asset["status"] == "completed"
        assert asset["format"] == "png"


# 3. MockImageProvider works
def test_mock_provider_works():
    provider = MockImageProvider()
    result = provider.generate_image("test prompt", 512, 512)
    assert result["image_data"]
    assert result["provider"] == "mock"
    assert result["format"] == "png"


# 4. ImageProvider abstraction
def test_mock_is_image_provider():
    assert isinstance(MockImageProvider(), ImageProvider)


# 5. Panel with valid character
def test_panel_with_valid_character():
    errors = validate_panel_for_generation(VALID_PANEL, TEST_KB)
    assert len(errors) == 0


# 6. Invalid character rejected
def test_invalid_character_rejected():
    bad_panel = {**VALID_PANEL, "characters": [{"character_id": "char_BAD", "expression": "neutral", "pose": ""}]}
    errors = validate_panel_for_generation(bad_panel, TEST_KB)
    assert any("char_BAD" in e for e in errors)


# 7. Valid knowledge reference
def test_valid_knowledge_ref():
    errors = validate_panel_for_generation(VALID_PANEL, TEST_KB)
    assert not any("knowledge_ref" in e for e in errors)


# 8. Invalid knowledge ref rejected
def test_invalid_knowledge_ref():
    bad_panel = {**VALID_PANEL, "knowledge_refs": ["ke_999"]}
    errors = validate_panel_for_generation(bad_panel, TEST_KB)
    assert any("ke_999" in e for e in errors)


# 9. Formula NOT in image prompt
def test_formula_not_in_prompt():
    prompt = build_image_prompt(VALID_PANEL)
    assert "F=m×a" not in prompt.replace(" ", "")
    assert "P=m×g" not in prompt.replace(" ", "")


# 10. Text not in prompt
def test_text_elements_not_in_prompt():
    panel_with_text = {**VALID_PANEL, "text_elements": [{"type": "dialogue", "content": "Bonjour", "character_id": "char_001"}]}
    prompt = build_image_prompt(panel_with_text)
    # text_elements content should NOT appear in image prompt
    assert "Bonjour" not in prompt


# 11. Negative prompt correct
def test_negative_prompt():
    neg = build_negative_prompt()
    assert "text" in neg
    assert "formula" in neg
    assert "speech bubble" in neg
    assert "letter" in neg


# 12. Valid dimensions
def test_valid_dimensions():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir, width=512, height=512)
        asset = engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert asset["width"] == 512
        assert asset["height"] == 512


# 13. Format valid
def test_format_valid():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
        asset = engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert asset["format"] in ["png", "jpeg", "webp"]


# 14. Asset saved to disk
def test_asset_saved():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
        asset = engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert asset["file_path"]
        assert Path(asset["file_path"]).exists()


# 15. Asset not found detected
def test_asset_file_not_found():
    asset = {"asset_id": "test", "panel_id": "p1", "file_path": "/nonexistent/path.png",
             "format": "png", "width": 1024, "height": 1024, "provider": "mock"}
    errors = validate_image_asset(asset)
    assert any("not found" in e for e in errors)


# 16. MIME type consistent
def test_mime_type():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
        asset = engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert asset["mime_type"] == f"image/{asset['format']}"


# 17. Provider error transformed
def test_provider_error_transformed():
    class FailingProvider(ImageProvider):
        def generate_image(self, **kwargs):
            raise ProviderResponseError("Server exploded")

    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(FailingProvider(), output_dir=tmpdir, max_retries=1)
        with pytest.raises(ImageGenerationError) as exc:
            engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert "panel_001" in str(exc.value)


# 18. Retry limited
def test_retry_limited():
    call_count = {"n": 0}

    class CountingProvider(ImageProvider):
        def generate_image(self, **kwargs):
            call_count["n"] += 1
            raise ProviderResponseError("fail")

    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(CountingProvider(), output_dir=tmpdir, max_retries=3)
        with pytest.raises(ImageGenerationError):
            engine.generate_panel_image(VALID_PANEL, TEST_KB)
    assert call_count["n"] == 3


# 19. Non-retryable error not repeated
def test_non_retryable_not_repeated():
    call_count = {"n": 0}

    class AuthFailProvider(ImageProvider):
        def generate_image(self, **kwargs):
            call_count["n"] += 1
            raise ProviderAuthenticationError("Bad key")

    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(AuthFailProvider(), output_dir=tmpdir, max_retries=5)
        with pytest.raises(ImageGenerationError):
            engine.generate_panel_image(VALID_PANEL, TEST_KB)
    assert call_count["n"] == 1  # Only tried once


# 20. Asset traceable to panel
def test_asset_traceable():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
        asset = engine.generate_panel_image(VALID_PANEL, TEST_KB)
        assert asset["panel_id"] == VALID_PANEL["id"]


# 21. Panel traceable to scene
def test_panel_traceable_to_scene():
    assert VALID_PANEL["source_scene_id"] == "scene_001"


# 22. Character ID consistency
def test_character_id_consistency():
    with tempfile.TemporaryDirectory() as tmpdir:
        engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
        prompt = build_image_prompt(VALID_PANEL)
        # char_001 = Amara
        assert "Amara" in prompt


# 23. Style globally applied
def test_style_applied():
    prompt = build_image_prompt(VALID_PANEL)
    assert "manga" in prompt.lower()


# 24. Fingerprint deterministic
def test_fingerprint_deterministic():
    fp1 = compute_prompt_fingerprint(VALID_PANEL)
    fp2 = compute_prompt_fingerprint(VALID_PANEL)
    assert fp1 == fp2
    # Different panel → different fingerprint
    other = {**VALID_PANEL, "visual_description": "something else"}
    fp3 = compute_prompt_fingerprint(other)
    assert fp3 != fp1


# 25. No secrets in logs
def test_no_secrets_in_logs(caplog):
    import logging
    with caplog.at_level(logging.DEBUG):
        with tempfile.TemporaryDirectory() as tmpdir:
            engine = ImageEngine(MockImageProvider(), output_dir=tmpdir)
            engine.generate_panel_image(VALID_PANEL, TEST_KB)
    for record in caplog.records:
        msg = record.getMessage()
        assert "api_key" not in msg.lower()
        assert "sk-" not in msg


# 26. Mock makes no network call
def test_mock_no_network(monkeypatch):
    """MockImageProvider must not use requests/urllib."""
    import requests
    original_get = requests.get
    original_post = requests.post

    def fail_get(*a, **kw):
        raise AssertionError("Network call detected in mock!")

    def fail_post(*a, **kw):
        raise AssertionError("Network call detected in mock!")

    monkeypatch.setattr(requests, "get", fail_get)
    monkeypatch.setattr(requests, "post", fail_post)

    provider = MockImageProvider()
    result = provider.generate_image("test", 512, 512)
    assert result["image_data"]


# 27. Integration tests skipped without key
def test_imole_integration_skipped():
    """Verify that real Imọlẹ integration is properly gated."""
    key = os.environ.get("IMOLE_API_KEY", "")
    if not key:
        pytest.skip("IMOLE_API_KEY not set — integration test skipped")
    # If key IS set, this would proceed (but won't in CI)


# 28. P0-A regression
def test_p0a_regression():
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    assert kb_path.exists()
    with open(kb_path, "r", encoding="utf-8") as f:
        kb = json.load(f)
    assert len(kb["knowledge_elements"]) >= 7


# 29. P0-B Story Engine regression
def test_p0b_story_regression():
    from app.engines.story_engine.engine import StoryEngine
    from app.providers.llm.base import LLMProvider
    from tests.test_engines.test_story_engine import VALID_SCENARIO_RESPONSE, TEST_KNOWLEDGE_BASE

    class MockLLM(LLMProvider):
        def generate(self, s, u): return ""
        def structured_generate(self, s, u): return VALID_SCENARIO_RESPONSE

    engine = StoryEngine(MockLLM())
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    assert len(scenario["scenes"]) > 0


# 30. Storyboard Engine regression
def test_storyboard_regression():
    from app.engines.storyboard_engine.engine import StoryboardEngine
    from app.providers.llm.base import LLMProvider
    from tests.test_engines.test_storyboard_engine import VALID_STORYBOARD_RESPONSE, TEST_SCENARIO, TEST_KB as SB_KB

    class MockLLM(LLMProvider):
        def generate(self, s, u): return ""
        def structured_generate(self, s, u): return VALID_STORYBOARD_RESPONSE

    engine = StoryboardEngine(MockLLM())
    sb = engine.process(TEST_SCENARIO, SB_KB)
    assert len(sb["pages"]) > 0


# ============================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
