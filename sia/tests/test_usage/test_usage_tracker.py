"""
Tests for the Imọlẹ usage tracking (UsageTracker).

Covers:
1.  Track a single LLM call
2.  Track an image generation
3.  Multiple calls
4.  Multiple stages
5.  Retries
6.  Cache hit
7.  Cache miss
8.  Provider error
9.  Full run report structure
10. Total cost when costs are available
11. Behavior when cost is unknown
12. Behavior when balance is unknown
13. No secret in the formatted report
14. Extractors read real values only
15. Extractors return None (UNKNOWN) when absent
"""

import sys
import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.usage import UsageTracker, ProviderCallRecord, UNKNOWN
from app.usage.extractors import (
    extract_llm_usage,
    extract_image_usage,
    extract_balance,
)


# ============================================================
# 1. Single LLM call
# ============================================================

def test_track_single_llm_call():
    t = UsageTracker()
    rec = t.record_call(stage="knowledge_engine", provider="imole",
                        model="gpt-5.6-luna", operation="llm",
                        duration_ms=1200)
    assert isinstance(rec, ProviderCallRecord)
    report = t.build_report().to_dict()
    assert report["totals"]["llm_calls"] == 1
    assert report["totals"]["image_generations"] == 0


# ============================================================
# 2. Track image generation
# ============================================================

def test_track_image_generation():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole",
                  model="imole-image", operation="image", duration_ms=5000)
    report = t.build_report().to_dict()
    assert report["totals"]["image_generations"] == 1


# ============================================================
# 3. Multiple calls
# ============================================================

def test_multiple_calls():
    t = UsageTracker()
    for _ in range(3):
        t.record_call(stage="image_engine", provider="imole",
                      model="imole-image", operation="image")
    report = t.build_report().to_dict()
    assert report["totals"]["image_generations"] == 3


# ============================================================
# 4. Multiple stages
# ============================================================

def test_multiple_stages():
    t = UsageTracker()
    t.record_call(stage="knowledge_engine", provider="imole", model="m", operation="llm")
    t.record_call(stage="story_engine", provider="imole", model="m", operation="llm")
    t.record_call(stage="image_engine", provider="imole", model="i", operation="image")
    report = t.build_report().to_dict()
    assert set(report["stages"].keys()) == {"knowledge_engine", "story_engine", "image_engine"}


# ============================================================
# 5. Retries
# ============================================================

def test_retries_counted():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", retries=2)
    report = t.build_report().to_dict()
    assert report["totals"]["retries"] == 2


# ============================================================
# 6. Cache hit
# ============================================================

def test_cache_hit():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", cache_hit=True)
    report = t.build_report().to_dict()
    assert report["totals"]["cache_hits"] == 1


# ============================================================
# 7. Cache miss
# ============================================================

def test_cache_miss():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", cache_hit=False)
    report = t.build_report().to_dict()
    assert report["totals"]["cache_misses"] == 1


# ============================================================
# 8. Provider error
# ============================================================

def test_provider_error():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", success=False, error="server error")
    report = t.build_report().to_dict()
    assert report["totals"]["errors"] == 1


# ============================================================
# 9. Full run report structure
# ============================================================

def test_full_run_report_structure():
    t = UsageTracker()
    t.record_call(stage="knowledge_engine", provider="imole", model="m", operation="llm")
    report = t.build_report().to_dict()
    assert "run_id" in report
    assert "started_at" in report
    assert "ended_at" in report
    assert "duration_ms" in report
    assert "totals" in report
    assert "cost" in report
    assert "balance" in report
    assert "stages" in report
    assert "calls" in report


# ============================================================
# 10. Total cost when costs are available
# ============================================================

def test_total_cost_when_available():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", cost_cauris=5.0)
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", cost_cauris=5.0)
    report = t.build_report().to_dict()
    assert report["cost"]["known_cauris"] == 10.0


# ============================================================
# 11. Cost unknown
# ============================================================

def test_cost_unknown():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="i",
                  operation="image", cost_cauris=None)
    report = t.build_report().to_dict()
    assert report["cost"]["known_cauris"] == UNKNOWN
    assert report["cost"]["calls_with_unknown_cost"] == 1


# ============================================================
# 12. Balance unknown
# ============================================================

def test_balance_unknown():
    t = UsageTracker()
    report = t.build_report().to_dict()
    assert report["balance"]["before"] == UNKNOWN
    assert report["balance"]["after"] == UNKNOWN


def test_balance_known():
    t = UsageTracker()
    t.set_balance_before(100.0)
    t.set_balance_after(90.0)
    report = t.build_report().to_dict()
    assert report["balance"]["before"] == 100.0
    assert report["balance"]["after"] == 90.0


# ============================================================
# 13. No secret in formatted report
# ============================================================

def test_no_secret_in_report():
    t = UsageTracker()
    t.record_call(stage="image_engine", provider="imole", model="imole-image",
                  operation="image", cost_cauris=5.0)
    text = t.format_report()
    # A fake secret should never appear (we never pass it in)
    assert "imole_live_" not in text
    assert "Bearer" not in text
    assert "Authorization" not in text
    # And the report is JSON-serializable without secrets
    report = t.build_report().to_dict()
    dumped = json.dumps(report)
    assert "imole_live_" not in dumped


# ============================================================
# 14. Extractors read real values only
# ============================================================

def test_extract_llm_usage_present():
    response = {
        "choices": [{"message": {"content": "{}"}}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150},
    }
    usage = extract_llm_usage(response)
    assert usage["input_tokens"] == 100
    assert usage["output_tokens"] == 50
    assert usage["total_tokens"] == 150
    # No explicit cost field → None
    assert usage["cost_cauris"] is None


def test_extract_llm_cost_present():
    response = {"usage": {"total_tokens": 10, "cost": 0.5}}
    usage = extract_llm_usage(response)
    assert usage["cost_cauris"] == 0.5


def test_extract_image_cost_present():
    response = {"cost": 5}
    usage = extract_image_usage(response)
    assert usage["cost_cauris"] == 5.0


def test_extract_balance_present():
    assert extract_balance({"balance": 42.0}) == 42.0
    assert extract_balance({"remaining_cauris": 7}) == 7.0


# ============================================================
# 15. Extractors return None (UNKNOWN) when absent
# ============================================================

def test_extract_llm_usage_absent():
    response = {"choices": [{"message": {"content": "{}"}}]}
    usage = extract_llm_usage(response)
    assert usage["input_tokens"] is None
    assert usage["output_tokens"] is None
    assert usage["cost_cauris"] is None


def test_extract_image_usage_absent():
    response = {"data": [{"url": "x"}]}
    usage = extract_image_usage(response)
    assert usage["cost_cauris"] is None


def test_extract_balance_absent():
    assert extract_balance({"foo": "bar"}) is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
