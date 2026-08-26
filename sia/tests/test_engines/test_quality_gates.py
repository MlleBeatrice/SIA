"""
Quality Gates & Readability Hardening Tests — F-15, F-16.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.engines.manga_composer.readability import (
    estimate_text_fits, check_text_element, check_page_readability,
    MIN_FONT_SIZE, MIN_FORMULA_SIZE,
)
from app.quality_gates import evaluate_quality, format_quality_report


# ============================================================
# F-16: readability
# ============================================================

def test_short_text_fits():
    assert estimate_text_fits("F = m a", 300, 120, MIN_FORMULA_SIZE) is True


def test_long_text_overflows_small_box():
    long_text = "x" * 2000
    assert estimate_text_fits(long_text, 100, 40, 10) is False


def test_empty_text_always_fits():
    assert estimate_text_fits("", 10, 10, 10) is True


def test_zero_box_never_fits():
    assert estimate_text_fits("hello", 0, 0, 12) is False


def test_check_text_element_flags_overflow():
    elem = {"type": "definition", "content": "y" * 1000}
    issues = check_text_element(elem, 100, 30)
    assert issues


def test_check_page_readability_ok():
    panel = {"id": "p1", "text_elements": [{"type": "dialogue", "content": "Salut!"}]}
    pos = {"x": 0, "y": 0, "w": 500, "h": 600}
    result = check_page_readability([(panel, pos)])
    assert result["passed"] is True


# ============================================================
# F-15: quality gates
# ============================================================

def _manga_pages(tmp_path, ratio_ok=True, with_pdf=True):
    pdf = tmp_path / "manga.pdf"
    if with_pdf:
        pdf.write_bytes(b"%PDF-1.4 fake")
    page_png = tmp_path / "page_001.png"
    page_png.write_bytes(b"\x89PNG\r\n\x1a\n")
    dims = {"width": 1080, "height": 1620} if ratio_ok else {"width": 1240, "height": 1754}
    return {
        "pages": [{"page_number": 1, "file_path": str(page_png),
                   "dimensions": dims, "knowledge_refs": ["ke_001"]}],
        "export": {"pdf_path": str(pdf) if with_pdf else None},
        "coverage_report": {"missing_elements": []},
    }


KB = {
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "critical",
         "content": {}, "provenance": {}},
    ],
}


def test_all_hard_gates_pass_is_ready(tmp_path):
    mp = _manga_pages(tmp_path)
    report = evaluate_quality(mp, KB, storyboard=None)
    assert report["ready"] is True
    names = {g["gate"] for g in report["gates"]}
    assert {"coverage", "pdf_valid", "pages_exist", "aspect_ratio"}.issubset(names)


def test_missing_pdf_fails_ready(tmp_path):
    mp = _manga_pages(tmp_path, with_pdf=False)
    report = evaluate_quality(mp, KB, storyboard=None)
    assert report["ready"] is False
    assert report["summary"]["hard_failed"] >= 1


def test_missing_critical_element_fails_ready(tmp_path):
    mp = _manga_pages(tmp_path)
    mp["coverage_report"]["missing_elements"] = ["ke_001"]
    report = evaluate_quality(mp, KB, storyboard=None)
    assert report["ready"] is False


def test_wrong_aspect_ratio_is_soft_only(tmp_path):
    mp = _manga_pages(tmp_path, ratio_ok=False)
    report = evaluate_quality(mp, KB, storyboard=None)
    # A4 ratio → aspect_ratio soft-fails but hard gates still pass → READY.
    assert report["ready"] is True
    ar = next(g for g in report["gates"] if g["gate"] == "aspect_ratio")
    assert ar["passed"] is False
    assert ar["severity"] == "soft"


def test_anti_repetition_gate_flags_always_full(tmp_path):
    mp = _manga_pages(tmp_path)
    # Storyboard where ke_005 renders full on 3 panels → offender.
    storyboard = {"pages": [{"panels": [
        {"id": "p1", "text_elements": [{"type": "formula", "source_knowledge_id": "ke_005", "render_full": True}]},
        {"id": "p2", "text_elements": [{"type": "formula", "source_knowledge_id": "ke_005", "render_full": True}]},
        {"id": "p3", "text_elements": [{"type": "formula", "source_knowledge_id": "ke_005", "render_full": True}]},
    ]}]}
    report = evaluate_quality(mp, KB, storyboard=storyboard)
    rep = next(g for g in report["gates"] if g["gate"] == "anti_repetition")
    assert rep["passed"] is False


def test_format_report_is_readable(tmp_path):
    mp = _manga_pages(tmp_path)
    report = evaluate_quality(mp, KB, storyboard=None)
    text = format_quality_report(report)
    assert "Quality Gates" in text
    assert "READY" in text


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
