"""
Cancellation & Error UX Hardening Tests — F-13, F-14, F-17.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.pipeline import Pipeline, PipelineCancelled
from app.errors import to_user_message, sanitize
from app.engines.image_engine.mock_provider import MockImageProvider
from app.providers.llm.base import LLMProvider

PDF_FIXTURE = Path(__file__).parent.parent / "fixtures" / "test_physics.pdf"


class _LLM(LLMProvider):
    def generate(self, s, u):
        return ""
    def structured_generate(self, s, u):
        return {"title": "x", "knowledge_elements": [], "relationships": []}


# ============================================================
# F-13: cooperative cancellation
# ============================================================

def test_cancel_before_first_stage(tmp_path):
    pipeline = Pipeline(_LLM(), MockImageProvider(),
                        output_dir=str(tmp_path / "run"),
                        cancel_check=lambda: True)
    report = pipeline.run(str(PDF_FIXTURE))
    assert report["status"] == "CANCELLED"
    assert report["error"]["step"] == "PDF Processor"


def test_no_cancel_runs_normally(tmp_path):
    # cancel_check returns False → normal completion path (may PASS/FAIL,
    # but never CANCELLED).
    pipeline = Pipeline(_LLM(), MockImageProvider(),
                        output_dir=str(tmp_path / "run"),
                        cancel_check=lambda: False)
    report = pipeline.run(str(PDF_FIXTURE))
    assert report["status"] != "CANCELLED"


# ============================================================
# F-14: error mapping (no secrets, friendly)
# ============================================================

def test_sanitize_redacts_key():
    msg = "auth failed with imole_live_ABCDEF1234567890 token"
    clean = sanitize(msg)
    assert "imole_live_ABCDEF1234567890" not in clean
    assert "[redacted]" in clean


def test_sanitize_redacts_api_key_assignment():
    assert "secret" not in sanitize("api_key=secret123")


def test_to_user_message_from_report_is_friendly():
    report = {"error": {"step": "Image Engine", "message": "rate limit hit"}}
    info = to_user_message(report=report)
    assert info["stage"] == "Image Engine"
    assert info["retryable"] is True
    assert "retry" in info["message"].lower()


def test_to_user_message_never_leaks_key():
    report = {"error": {"step": "Knowledge Engine",
                        "message": "boom imole_live_SECRET99999999"}}
    info = to_user_message(report=report)
    assert "imole_live_SECRET99999999" not in info["message"]


def test_to_user_message_from_exception():
    info = to_user_message(exception=RuntimeError("connection timeout"))
    assert info["retryable"] is True


# ============================================================
# F-17: UI professionalism (no decorative emojis, no key display)
# ============================================================

def test_ui_has_no_decorative_emojis():
    source = (Path(__file__).parent.parent.parent / "app_ui.py").read_text(encoding="utf-8")
    for emoji in ["📚", "🚀", "✅", "❌", "🔍", "⬇️", "📖", "⚠️"]:
        assert emoji not in source, f"UI still contains decorative emoji {emoji}"


def test_ui_still_hides_api_key():
    source = (Path(__file__).parent.parent.parent / "app_ui.py").read_text(encoding="utf-8")
    assert "api_key[-4:]" not in source
    assert "api_key[:" not in source


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
