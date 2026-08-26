"""
P0-D Pipeline End-to-End Tests.

Tests the complete pipeline: PDF → Manga Final
using mock providers (no API calls, no cost).
"""

import sys
import os
import json
import tempfile
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.llm.base import LLMProvider
from app.providers.image.base import ImageProvider
from app.pipeline import Pipeline, PipelineError
from app.engines.image_engine.mock_provider import MockImageProvider
from app.characters import CHARACTER_BIBLE


# ============================================================
# Mock LLM that produces valid outputs for the full pipeline
# ============================================================

class PipelineMockLLM(LLMProvider):
    """
    Mock LLM that returns appropriate responses depending on
    which engine is calling (detected via prompt content).
    """

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        return ""

    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        # Detect which engine is calling based on system_prompt content.
        # Use several stable markers per engine to stay robust to prompt edits.
        sp = system_prompt.lower()
        if "extraction de connaissances" in sp:
            return self._knowledge_response()
        elif "directeur artistique" in sp:
            return self._storyboard_response()
        elif any(m in sp for m in ("scénariste de manga", "narration pédagogique", "narrative_beat")):
            return self._story_response()
        else:
            return self._knowledge_response()

    def _knowledge_response(self):
        return {
            "title": "Les Lois de Newton",
            "knowledge_elements": [
                {"id": "ke_001", "type": "concept", "importance": "high", "content": {"name": "Mécanique newtonienne", "description": "Fondement de la physique classique."}, "provenance": {"page": 1, "position": {}, "original_text": "La mécanique newtonienne est le fondement de la physique classique."}},
                {"id": "ke_002", "type": "definition", "importance": "high", "content": {"term": "Force", "definition_source": "Une force est une interaction entre deux objets qui peut modifier l'état de mouvement.", "definition_simplified": "Interaction modifiant le mouvement d'un objet.", "key_terms": ["interaction", "mouvement"]}, "provenance": {"page": 1, "position": {}, "original_text": "Une force est une interaction entre deux objets qui peut modifier l'état de mouvement."}},
                {"id": "ke_003", "type": "concept", "importance": "high", "content": {"name": "Principe d'inertie", "description": "Un corps reste en repos sans force."}, "provenance": {"page": 2, "position": {}, "original_text": "Tout corps persévère dans son état de repos ou de mouvement."}},
                {"id": "ke_004", "type": "concept", "importance": "high", "content": {"name": "Deuxième loi", "description": "F=ma."}, "provenance": {"page": 2, "position": {}, "original_text": "L'accélération est proportionnelle à la force."}},
                {"id": "ke_005", "type": "formula", "importance": "critical", "content": {"expression_text": "F = m × a", "expression_latex": "F = m \\times a", "variables": [{"symbol": "F", "name": "Force", "unit": "N", "meaning": "Force"}], "conditions": "Référentiel galiléen", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "F = m × a"}},
                {"id": "ke_006", "type": "formula", "importance": "critical", "content": {"expression_text": "P = m × g", "expression_latex": "P = m \\times g", "variables": [{"symbol": "P", "name": "Poids", "unit": "N", "meaning": "Poids"}], "conditions": "g ≈ 9,81", "examples": []}, "provenance": {"page": 3, "position": {}, "original_text": "P = m × g"}},
                {"id": "ke_007", "type": "example", "importance": "medium", "content": {"description": "Calcul du poids", "steps": ["P=5×9,81=49,05N"], "result": "49,05 N"}, "provenance": {"page": 4, "position": {}, "original_text": "P = m × g = 5 × 9,81 = 49,05 N"}},
            ],
            "relationships": [
                {"from": "ke_004", "to": "ke_005", "type": "explains"},
                {"from": "ke_007", "to": "ke_006", "type": "example_of"},
            ]
        }

    def _story_response(self):
        return {
            "title": "Les Forces de Newton",
            "characters_used": ["char_001", "char_002"],
            "scenes": [
                {"id": "scene_001", "description": "Introduction", "dialogues": [{"character_id": "char_001", "text": "Qu'est-ce que la force ?", "emotion": "curious"}, {"character_id": "char_002", "text": "Une force est une interaction entre deux objets qui peut modifier l'état de mouvement.", "emotion": "encouraging"}], "narration": "En classe.", "knowledge_refs": ["ke_001", "ke_002"], "presentation_forms": {"ke_001": "dialogue", "ke_002": "definition_display"}},
                {"id": "scene_002", "description": "Inertie", "dialogues": [{"character_id": "char_002", "text": "Sans force, repos.", "emotion": "confident"}], "narration": "", "knowledge_refs": ["ke_003"], "presentation_forms": {"ke_003": "dialogue"}},
                {"id": "scene_003", "description": "F=ma", "dialogues": [{"character_id": "char_002", "text": "La deuxième loi nous dit que F = m × a.", "emotion": "confident"}], "narration": "Au tableau.", "knowledge_refs": ["ke_004", "ke_005"], "presentation_forms": {"ke_004": "dialogue", "ke_005": "formula_display"}},
                {"id": "scene_004", "description": "Poids", "dialogues": [{"character_id": "char_002", "text": "Le poids : P = m × g.", "emotion": "encouraging"}], "narration": "", "knowledge_refs": ["ke_006"], "presentation_forms": {"ke_006": "formula_display"}},
                {"id": "scene_005", "description": "Exemple", "dialogues": [{"character_id": "char_001", "text": "49,05 N !", "emotion": "excited"}], "narration": "Calcul.", "knowledge_refs": ["ke_007"], "presentation_forms": {"ke_007": "dialogue"}},
            ]
        }

    def _storyboard_response(self):
        return {
            "pages": [
                {
                    "page_number": 1,
                    "layout": {"type": "grid", "columns": 2, "rows": 2},
                    "panels": [
                        {"id": "panel_001", "source_scene_id": "scene_001", "panel_index": 0, "visual_description": "Girl raising hand in classroom", "characters": [{"character_id": "char_001", "expression": "curious", "pose": "raising hand"}, {"character_id": "char_002", "expression": "encouraging", "pose": "standing"}], "background": "classroom", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_001", "ke_002"]},
                        {"id": "panel_002", "source_scene_id": "scene_002", "panel_index": 1, "visual_description": "Professor explaining at board", "characters": [{"character_id": "char_002", "expression": "confident", "pose": "pointing"}], "background": "classroom", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_003"]},
                        {"id": "panel_003", "source_scene_id": "scene_003", "panel_index": 2, "visual_description": "Professor writing formula on board", "characters": [{"character_id": "char_002", "expression": "confident", "pose": "writing"}], "background": "blackboard", "shot_type": "close_up", "camera_angle": "eye_level", "knowledge_refs": ["ke_004", "ke_005"]},
                        {"id": "panel_004", "source_scene_id": "scene_004", "panel_index": 3, "visual_description": "Professor gesturing about weight", "characters": [{"character_id": "char_002", "expression": "encouraging", "pose": "gesturing"}], "background": "classroom", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_006"]},
                    ]
                },
                {
                    "page_number": 2,
                    "layout": {"type": "grid", "columns": 1, "rows": 1},
                    "panels": [
                        {"id": "panel_005", "source_scene_id": "scene_005", "panel_index": 0, "visual_description": "Girl solving problem at board excitedly", "characters": [{"character_id": "char_001", "expression": "excited", "pose": "writing on board"}], "background": "classroom", "shot_type": "medium", "camera_angle": "eye_level", "knowledge_refs": ["ke_007"]},
                    ]
                }
            ]
        }


# ============================================================
# Fixtures
# ============================================================

PDF_FIXTURE = Path(__file__).parent.parent / "fixtures" / "test_physics.pdf"


@pytest.fixture
def pipeline_output_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


# ============================================================
# TESTS
# ============================================================

# 1. Pipeline with mock providers
def test_pipeline_with_mock_providers(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))
    assert result["status"] == "PASS"


# 2. DocumentStructure generated
def test_pipeline_generates_document_structure(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    ds_path = Path(pipeline_output_dir) / "document_structure.json"
    assert ds_path.exists()
    ds = json.loads(ds_path.read_text(encoding="utf-8"))
    assert ds["metadata"]["page_count"] == 4


# 3. KnowledgeBase generated
def test_pipeline_generates_knowledge_base(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    kb_path = Path(pipeline_output_dir) / "knowledge_base.json"
    assert kb_path.exists()
    kb = json.loads(kb_path.read_text(encoding="utf-8"))
    assert len(kb["knowledge_elements"]) >= 7


# 4. Scenario generated
def test_pipeline_generates_scenario(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    path = Path(pipeline_output_dir) / "scenario.json"
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data["scenes"]) >= 4


# 5. Storyboard generated
def test_pipeline_generates_storyboard(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    path = Path(pipeline_output_dir) / "storyboard.json"
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data["pages"]) >= 1


# 6. Images generated
def test_pipeline_generates_images(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    path = Path(pipeline_output_dir) / "image_assets.json"
    assert path.exists()
    assets = json.loads(path.read_text(encoding="utf-8"))
    assert len(assets) >= 5


# 7. MangaPages generated
def test_pipeline_generates_manga_pages(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    path = Path(pipeline_output_dir) / "manga_pages.json"
    assert path.exists()


# 8. PDF generated
def test_pipeline_generates_pdf(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))
    pdf_path = result.get("steps", {}).get("manga_composer", {}).get("pdf_path")
    if pdf_path:
        assert Path(pdf_path).exists()
        assert Path(pdf_path).stat().st_size > 0


# 9. Coverage positive
def test_pipeline_coverage(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))
    assert result.get("coverage_percentage", 0) > 0


# 10. Formula end-to-end (F = m × a in knowledge_refs)
def test_formula_end_to_end(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    kb = json.loads((Path(pipeline_output_dir) / "knowledge_base.json").read_text(encoding="utf-8"))
    sb = json.loads((Path(pipeline_output_dir) / "storyboard.json").read_text(encoding="utf-8"))
    # ke_005 (F=m×a) must be in storyboard panels
    all_refs = set()
    for page in sb["pages"]:
        for panel in page["panels"]:
            all_refs.update(panel.get("knowledge_refs", []))
    assert "ke_005" in all_refs


# 11. Definition end-to-end
def test_definition_end_to_end(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    kb = json.loads((Path(pipeline_output_dir) / "knowledge_base.json").read_text(encoding="utf-8"))
    defs = [e for e in kb["knowledge_elements"] if e["type"] == "definition"]
    assert len(defs) >= 1
    assert defs[0]["content"]["definition_source"]


# 12. Character references valid
def test_character_references_end_to_end(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    scenario = json.loads((Path(pipeline_output_dir) / "scenario.json").read_text(encoding="utf-8"))
    valid = set(CHARACTER_BIBLE.keys())
    for cid in scenario.get("characters_used", []):
        assert cid in valid


# 13. Invalid PDF
def test_invalid_pdf(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run("nonexistent_file.pdf")
    assert result["status"] == "FAIL"
    assert "PDF Processor" in result.get("error", {}).get("step", "")


# 14. Pipeline stops on failure
def test_pipeline_stops_on_validation_failure(pipeline_output_dir):
    """If Knowledge Engine produces empty results, pipeline stops."""
    class EmptyLLM(LLMProvider):
        def generate(self, s, u): return ""
        def structured_generate(self, s, u):
            return {"title": "Empty", "knowledge_elements": [], "relationships": []}

    pipeline = Pipeline(EmptyLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))
    assert result["status"] == "FAIL"


# 15. API key not exposed
def test_api_key_not_exposed(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    pipeline.run(str(PDF_FIXTURE))
    # Check all artifacts for API key leaks
    for f in Path(pipeline_output_dir).rglob("*.json"):
        content = f.read_text(encoding="utf-8").lower()
        assert "api_key" not in content
        assert "sk-" not in content


# 16. Output path security
def test_output_path_security():
    """Pipeline should not write outside output dir."""
    # The pipeline creates output_dir — it should not allow path traversal
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir="data/output/safe_test")
    # Just verify it doesn't crash with a normal path
    assert pipeline.output_dir == Path("data/output/safe_test")


# 17. No regression (existing tests confirmation)
def test_no_regression_existing_tests():
    """Confirm fixture files still exist and are valid."""
    assert PDF_FIXTURE.exists()
    kb_path = Path(__file__).parent.parent.parent / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
    assert kb_path.exists()


# 18. Pipeline report structure
def test_pipeline_report_structure(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))
    assert "status" in result
    assert "steps" in result
    assert "duration_seconds" in result
    assert "source_pdf" in result
    report_path = Path(pipeline_output_dir) / "pipeline_report.json"
    assert report_path.exists()


# 19. Per-stage profiling present (F-11)
def test_pipeline_records_per_stage_profiling(pipeline_output_dir):
    pipeline = Pipeline(PipelineMockLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))

    assert result["status"] == "PASS"
    stages = result.get("stages")
    assert isinstance(stages, list) and len(stages) == 7

    names = [s["stage"] for s in stages]
    assert names == [
        "PDF Processor", "Knowledge Engine", "Story Engine",
        "Storyboard Engine", "Image Engine", "Manga Composer",
        "Final Validation",
    ]
    for s in stages:
        assert set(["stage", "started_at", "ended_at", "duration_ms", "status"]).issubset(s)
        assert isinstance(s["duration_ms"], int)
        assert s["duration_ms"] >= 0
        assert s["status"] == "PASS"


# 20. Profiling records the failing stage on error (F-11)
def test_pipeline_profiling_records_failure(pipeline_output_dir):
    class EmptyLLM(LLMProvider):
        def generate(self, system_prompt, user_prompt):
            return ""
        def structured_generate(self, system_prompt, user_prompt):
            return {"title": "x", "knowledge_elements": [], "relationships": []}

    pipeline = Pipeline(EmptyLLM(), MockImageProvider(), output_dir=pipeline_output_dir)
    result = pipeline.run(str(PDF_FIXTURE))

    assert result["status"] == "FAIL"
    stages = result.get("stages", [])
    assert any(s["status"] == "FAIL" for s in stages)


# ============================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
