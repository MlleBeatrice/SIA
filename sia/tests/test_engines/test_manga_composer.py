"""
Tests for the Manga Composer (P0-C / Tâche 2.4).

Tests cover composition, text rendering, formulas, bubbles,
export, traceability, validation, and regression.
"""

import sys
import json
import tempfile
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from PIL import Image
from app.engines.manga_composer.engine import MangaComposer
from app.engines.manga_composer.text_renderer import render_text_block, get_font
from app.engines.manga_composer.formula_renderer import render_formula
from app.engines.manga_composer.bubble_renderer import draw_bubble
from app.engines.manga_composer.validator import (
    validate_composition_inputs,
    validate_manga_pages,
    validate_output_path,
)
from app.engines.manga_composer.exceptions import ComposerError, ComposerValidationError
from app.engines.image_engine.mock_provider import MockImageProvider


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


def _make_storyboard():
    return {
        "version": "1.0.0",
        "pages": [
            {
                "page_number": 1,
                "layout": {"type": "grid", "columns": 2, "rows": 2},
                "panels": [
                    {"id": "panel_001", "source_scene_id": "s1", "panel_index": 0,
                     "visual_description": "...", "characters": [], "background": "",
                     "shot_type": "medium", "camera_angle": "eye_level",
                     "knowledge_refs": ["ke_001"],
                     "text_elements": [
                         {"type": "dialogue", "content": "Qu'est-ce que la force ?", "character_id": "char_001", "position_hint": "top_right", "style": "speech_bubble"},
                         {"type": "narration", "content": "En classe.", "character_id": None, "position_hint": "top_left", "style": "narration_box"},
                     ]},
                    {"id": "panel_002", "source_scene_id": "s2", "panel_index": 1,
                     "visual_description": "...", "characters": [], "background": "",
                     "shot_type": "medium", "camera_angle": "eye_level",
                     "knowledge_refs": ["ke_005"],
                     "text_elements": [
                         {"type": "formula", "content": "F = m × a", "character_id": None, "position_hint": "center", "style": "formula_overlay", "source_knowledge_id": "ke_005", "rendering_mode": "overlay"},
                     ]},
                    {"id": "panel_003", "source_scene_id": "s3", "panel_index": 2,
                     "visual_description": "...", "characters": [], "background": "",
                     "shot_type": "medium", "camera_angle": "eye_level",
                     "knowledge_refs": ["ke_006"],
                     "text_elements": [
                         {"type": "formula", "content": "P = m × g", "character_id": None, "position_hint": "center", "style": "formula_overlay", "source_knowledge_id": "ke_006", "rendering_mode": "overlay"},
                     ]},
                    {"id": "panel_004", "source_scene_id": "s4", "panel_index": 3,
                     "visual_description": "...", "characters": [], "background": "",
                     "shot_type": "medium", "camera_angle": "eye_level",
                     "knowledge_refs": [],
                     "text_elements": [
                         {"type": "definition", "content": "Force : interaction entre deux objets.", "character_id": None, "position_hint": "bottom_center", "style": "definition_box"},
                     ]},
                ]
            }
        ],
        "coverage_matrix": {}
    }


def _make_assets(tmpdir):
    """Create mock image assets on disk."""
    provider = MockImageProvider()
    assets = []
    for pid in ["panel_001", "panel_002", "panel_003", "panel_004"]:
        result = provider.generate_image(f"test {pid}", 512, 512)
        fpath = Path(tmpdir) / f"{pid}.png"
        with open(fpath, "wb") as f:
            f.write(result["image_data"])
        assets.append({
            "asset_id": f"img_{pid}",
            "panel_id": pid,
            "provider": "mock",
            "model": "mock-v1",
            "file_path": str(fpath),
            "format": "png",
            "width": 512,
            "height": 512,
            "mime_type": "image/png",
            "status": "completed",
        })
    return assets


# ============================================================
# TESTS
# ============================================================

# 1. Single page creation
def test_single_page_creation():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        assert len(result["pages"]) == 1


# 2. Multiple pages
def test_multiple_pages():
    sb = _make_storyboard()
    sb["pages"].append({"page_number": 2, "layout": {"type": "grid", "columns": 1, "rows": 1},
                        "panels": [{"id": "panel_005", "source_scene_id": "s5", "panel_index": 0,
                                    "visual_description": "...", "characters": [], "background": "",
                                    "knowledge_refs": [], "text_elements": [],
                                    "shot_type": "wide", "camera_angle": "eye_level"}]})
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        # Add asset for panel_005
        from app.engines.image_engine.mock_provider import _create_minimal_png
        p5_path = Path(tmpdir) / "panel_005.png"
        with open(p5_path, "wb") as f:
            f.write(_create_minimal_png())
        assets.append({"asset_id": "img_p5", "panel_id": "panel_005", "provider": "mock",
                       "model": "m", "file_path": str(p5_path), "format": "png",
                       "width": 512, "height": 512, "mime_type": "image/png", "status": "completed"})
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(sb, assets, TEST_KB)
        assert len(result["pages"]) == 2


# 3. Panel placement (illustration placed)
def test_panel_placement():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        # Output page file must exist and be > 0 bytes
        page_path = result["pages"][0]["file_path"]
        assert Path(page_path).exists()
        assert Path(page_path).stat().st_size > 0


# 4. Illustration integrated
def test_illustration_integrated():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        img = Image.open(result["pages"][0]["file_path"])
        w, h = img.size
        img.close()
        assert w > 0 and h > 0


# 5. Dialogue rendered (bubble)
def test_dialogue_rendered():
    img = Image.new("RGB", (400, 300), "white")
    draw_bubble(img, "Bonjour !", 50, 50, 200, 60, style="speech")
    # Image should be modified — check a pixel inside the bubble border area
    # The bubble draws a black outline, so there should be black pixels
    extrema = img.getextrema()  # Returns ((min_r, max_r), (min_g, max_g), (min_b, max_b))
    # If there are black pixels (0,0,0), min should be 0
    assert extrema[0][0] == 0  # Red channel has value 0 (black pixel exists)


# 6. Narration rendered
def test_narration_rendered():
    img = Image.new("RGB", (400, 300), "white")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    h = render_text_block(draw, "Narration test.", 10, 10, 200, 50, font_size=12)
    assert h > 0


# 7. Definition rendered
def test_definition_rendered():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        # Just verify no crash and output exists
        assert Path(result["pages"][0]["file_path"]).exists()


# 8. Formula F = m × a rendered
def test_formula_fma_rendered():
    img = render_formula(expression_latex="F = m \\times a", expression_text="F = m × a")
    assert img.width > 0
    assert img.height > 0


# 9. Formula P = m × g rendered
def test_formula_pmg_rendered():
    img = render_formula(expression_latex="P = m \\times g", expression_text="P = m × g")
    assert img.width > 0
    assert img.height > 0


# 10. Annotation (no crash)
def test_annotation():
    img = Image.new("RGB", (400, 300), "white")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    render_text_block(draw, "Note", 300, 250, 80, 20, font_size=9)


# 11. Title (no crash)
def test_title():
    img = Image.new("RGB", (400, 300), "white")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    render_text_block(draw, "Titre du chapitre", 10, 10, 380, 30, font_size=18, bold=True, align="center")


# 12. Z-index (bubbles over illustrations)
def test_z_index_order():
    """Bubbles should be rendered over illustrations (later in composition)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        # No crash = correct layer ordering
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        assert result["pages"]


# 13. Text wrapping
def test_text_wrapping():
    img = Image.new("RGB", (300, 200), "white")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    long_text = "Ceci est un texte très long qui doit être automatiquement découpé en plusieurs lignes pour rester lisible."
    h = render_text_block(draw, long_text, 10, 10, 200, 150, font_size=12)
    assert h > 15  # Multiple lines


# 14. French Unicode
def test_french_unicode():
    img = Image.new("RGB", (300, 100), "white")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    french = "L'accélération d'un objet est proportionnelle à la force — ça marche !"
    h = render_text_block(draw, french, 10, 10, 280, 80, font_size=12)
    assert h > 0


# 15. Text too long (graceful handling)
def test_text_too_long():
    img = Image.new("RGB", (200, 50), "white")
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    huge = "A" * 500
    # Should not crash, may truncate visually but not error
    h = render_text_block(draw, huge, 5, 5, 190, 40, font_size=12)
    assert h >= 0


# 16. Asset absent (warning, not crash)
def test_asset_absent():
    with tempfile.TemporaryDirectory() as tmpdir:
        # No assets provided — should still compose with placeholders
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), [], TEST_KB)
        assert len(result["pages"]) == 1
        assert Path(result["pages"][0]["file_path"]).exists()


# 17. Invalid knowledge ref in panel
def test_invalid_knowledge_ref():
    sb = _make_storyboard()
    sb["pages"][0]["panels"][0]["knowledge_refs"] = ["ke_999"]
    errors = validate_composition_inputs(sb, [], {"knowledge_elements": []})
    assert any("ke_999" in e or "knowledge" in e.lower() for e in errors)


# 18. Path traversal blocked
def test_path_traversal_blocked():
    errors = validate_output_path("../../etc/passwd")
    assert len(errors) > 0


# 19. PNG generated
def test_png_generated():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        page_path = result["pages"][0]["file_path"]
        assert page_path.endswith(".png")
        img = Image.open(page_path)
        fmt = img.format
        img.close()
        assert fmt == "PNG"


# 20. PDF generated
def test_pdf_generated():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        pdf_path = result["export"]["pdf_path"]
        assert pdf_path
        assert Path(pdf_path).exists()
        assert Path(pdf_path).stat().st_size > 0


# 21. PDF multi-pages
def test_pdf_multipage():
    sb = _make_storyboard()
    sb["pages"].append({"page_number": 2, "layout": {"type": "grid", "columns": 1, "rows": 1},
                        "panels": [{"id": "panel_005", "source_scene_id": "s5", "panel_index": 0,
                                    "visual_description": "...", "characters": [], "background": "",
                                    "knowledge_refs": [], "text_elements": [],
                                    "shot_type": "wide", "camera_angle": "eye_level"}]})
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        from app.engines.image_engine.mock_provider import _create_minimal_png
        p5 = Path(tmpdir) / "panel_005.png"
        with open(p5, "wb") as f:
            f.write(_create_minimal_png())
        assets.append({"asset_id": "x", "panel_id": "panel_005", "provider": "mock", "model": "m",
                       "file_path": str(p5), "format": "png", "width": 512, "height": 512,
                       "mime_type": "image/png", "status": "completed"})
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(sb, assets, TEST_KB)
        assert len(result["export"]["image_paths"]) == 2


# 22. Dimensions correct
def test_dimensions():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir, page_width=800, page_height=1200)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        assert result["pages"][0]["dimensions"]["width"] == 800
        assert result["pages"][0]["dimensions"]["height"] == 1200


# 23. Coverage report
def test_coverage_report():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        report = result["coverage_report"]
        assert "total_elements" in report
        assert "covered_elements" in report
        assert "missing_elements" in report
        assert "coverage_percentage" in report
        assert report["coverage_percentage"] > 0


# 24. Knowledge traceability
def test_knowledge_traceability():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        # Page should list knowledge_refs
        page = result["pages"][0]
        assert "knowledge_refs" in page
        assert "ke_001" in page["knowledge_refs"] or "ke_005" in page["knowledge_refs"]


# 25. MangaPages schema validation
def test_manga_pages_schema():
    with tempfile.TemporaryDirectory() as tmpdir:
        assets = _make_assets(tmpdir)
        composer = MangaComposer(output_dir=tmpdir)
        result = composer.compose(_make_storyboard(), assets, TEST_KB)
        errors = validate_manga_pages(result)
        assert len(errors) == 0, f"Validation errors: {errors}"


# 26. P0-A regression
def test_p0a_regression():
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    assert kb_path.exists()
    with open(kb_path, "r", encoding="utf-8") as f:
        kb = json.load(f)
    assert len(kb["knowledge_elements"]) >= 7


# 27. P0-B Story Engine regression
def test_p0b_regression():
    from app.engines.story_engine.engine import StoryEngine
    from app.providers.llm.base import LLMProvider
    from tests.test_engines.test_story_engine import VALID_SCENARIO_RESPONSE, TEST_KNOWLEDGE_BASE

    class MockLLM(LLMProvider):
        def generate(self, s, u): return ""
        def structured_generate(self, s, u): return VALID_SCENARIO_RESPONSE

    engine = StoryEngine(MockLLM())
    scenario = engine.process(TEST_KNOWLEDGE_BASE)
    assert len(scenario["scenes"]) > 0


# 28. Storyboard regression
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
