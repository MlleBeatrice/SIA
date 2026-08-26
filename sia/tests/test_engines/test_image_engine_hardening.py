"""
Image Engine Hardening Tests — F-01, F-02, F-03, F-13.

Covers:
- F-03: fingerprint includes prompt/negative/provider/model/dimensions.
- F-02: local cache hit reuses a PNG without calling the provider.
- F-13: resume — a second run reuses cached assets (no new provider calls).
- F-01: bounded-concurrency generation preserves order and produces all
        assets; partial failure is surfaced.
"""

import sys
import time
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.image.base import ImageProvider
from app.engines.image_engine.engine import ImageEngine
from app.engines.image_engine.mock_provider import MockImageProvider, _create_minimal_png
from app.engines.image_engine.cache import ImageCache
from app.engines.image_engine.prompt_builder import compute_prompt_fingerprint


# ============================================================
# Test providers
# ============================================================

class CountingProvider(ImageProvider):
    """Mock provider that counts calls (thread-safe) and can add latency."""

    def __init__(self, latency: float = 0.0):
        self.latency = latency
        self.calls = 0
        self._lock = threading.Lock()
        self.max_in_flight = 0
        self._in_flight = 0
        self.model = "counting-v1"
        self.name = "counting"

    def generate_image(self, prompt, width=1024, height=1024, style="auto",
                       seed=None, reference_images=None):
        with self._lock:
            self.calls += 1
            self._in_flight += 1
            self.max_in_flight = max(self.max_in_flight, self._in_flight)
        try:
            if self.latency:
                time.sleep(self.latency)
        finally:
            with self._lock:
                self._in_flight -= 1
        return {
            "image_url": None,
            "image_data": _create_minimal_png(),
            "format": "png",
            "width": width,
            "height": height,
            "seed": 1,
            "provider": "counting",
            "model": "counting-v1",
            "duration": self.latency,
        }


class FailingOnePanelProvider(CountingProvider):
    """Fails generation for one specific prompt substring."""

    def __init__(self, fail_on: str):
        super().__init__()
        self.fail_on = fail_on

    def generate_image(self, prompt, **kwargs):
        if self.fail_on in prompt:
            raise RuntimeError("boom")
        return super().generate_image(prompt, **kwargs)


def _make_storyboard(n: int) -> dict:
    panels = []
    matrix = {}
    for i in range(n):
        pid = f"panel_{i:03d}"
        panels.append({
            "id": pid,
            "source_scene_id": "scene_001",
            "panel_index": i,
            "visual_description": f"Scene number {i} in a classroom",
            "characters": [],
            "background": "classroom",
            "shot_type": "medium",
            "camera_angle": "eye_level",
            "knowledge_refs": ["ke_001"],
            "text_elements": [],
            "image_prompt": f"prompt for panel {i}",
            "negative_prompt": "",
        })
        matrix[f"ke_{i:03d}"] = [pid]
    return {
        "version": "1.0.0",
        "pages": [{"page_number": 1, "layout": {}, "panels": panels}],
        "coverage_matrix": matrix,
    }


KB = {
    "metadata": {"source_file": "t.pdf", "title": "T", "extraction_date": "2026"},
    "educational_profile": {},
    "knowledge_elements": [
        {"id": "ke_001", "type": "concept", "importance": "high",
         "content": {"name": "Force", "description": "..."},
         "provenance": {"page": 1, "position": {}, "original_text": "..."}},
    ],
    "relationships": [],
}


# ============================================================
# F-03: fingerprint completeness
# ============================================================

def test_fingerprint_changes_with_prompt():
    panel = {"visual_description": "x"}
    a = compute_prompt_fingerprint(panel, prompt="hello")
    b = compute_prompt_fingerprint(panel, prompt="world")
    assert a != b


def test_fingerprint_changes_with_negative_prompt():
    panel = {"visual_description": "x"}
    a = compute_prompt_fingerprint(panel, prompt="p", negative_prompt="n1")
    b = compute_prompt_fingerprint(panel, prompt="p", negative_prompt="n2")
    assert a != b


def test_fingerprint_changes_with_model_and_provider():
    panel = {"visual_description": "x"}
    a = compute_prompt_fingerprint(panel, prompt="p", provider="imole", model="m1")
    b = compute_prompt_fingerprint(panel, prompt="p", provider="imole", model="m2")
    c = compute_prompt_fingerprint(panel, prompt="p", provider="other", model="m1")
    assert a != b
    assert a != c


def test_fingerprint_changes_with_dimensions():
    panel = {"visual_description": "x"}
    a = compute_prompt_fingerprint(panel, prompt="p", width=512, height=512)
    b = compute_prompt_fingerprint(panel, prompt="p", width=1024, height=1024)
    assert a != b


def test_fingerprint_is_deterministic():
    panel = {"visual_description": "x"}
    a = compute_prompt_fingerprint(panel, prompt="p", model="m", width=1)
    b = compute_prompt_fingerprint(panel, prompt="p", model="m", width=1)
    assert a == b


# ============================================================
# F-02 / F-13: cache and resume
# ============================================================

def test_cache_hit_avoids_second_generation(tmp_path):
    provider = CountingProvider()
    cache_dir = tmp_path / "cache"
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"

    sb = _make_storyboard(3)

    e1 = ImageEngine(provider, output_dir=str(out1),
                     cache_dir=str(cache_dir), max_concurrent=1)
    a1 = e1.process_storyboard(sb, KB)
    assert len(a1) == 3
    assert provider.calls == 3
    assert all(not a["cache_hit"] for a in a1)

    # Second run, fresh engine, SAME cache dir → all hits, no new calls (F-13).
    e2 = ImageEngine(provider, output_dir=str(out2),
                     cache_dir=str(cache_dir), max_concurrent=1)
    a2 = e2.process_storyboard(sb, KB)
    assert len(a2) == 3
    assert provider.calls == 3, "no new provider calls on resume"
    assert all(a["cache_hit"] for a in a2)
    # Output files were still materialized into run2.
    for a in a2:
        assert Path(a["file_path"]).exists()


def test_cache_disabled_always_generates(tmp_path):
    provider = CountingProvider()
    sb = _make_storyboard(2)
    e = ImageEngine(provider, output_dir=str(tmp_path / "o"),
                    cache_enabled=False, max_concurrent=1)
    e.process_storyboard(sb, KB)
    e2 = ImageEngine(provider, output_dir=str(tmp_path / "o2"),
                     cache_enabled=False, max_concurrent=1)
    e2.process_storyboard(sb, KB)
    assert provider.calls == 4


def test_corrupt_cache_entry_is_a_miss(tmp_path):
    cache = ImageCache(str(tmp_path / "c"))
    fp = "deadbeef"
    # Write a corrupt (empty) png + meta.
    png = tmp_path / "c" / f"{fp}.png"
    meta = tmp_path / "c" / f"{fp}.json"
    png.write_bytes(b"")
    meta.write_text("{}", encoding="utf-8")
    assert cache.get(fp) is None


# ============================================================
# F-01: bounded concurrency
# ============================================================

def test_parallel_generation_preserves_order_and_count(tmp_path):
    provider = CountingProvider(latency=0.05)
    sb = _make_storyboard(6)
    e = ImageEngine(provider, output_dir=str(tmp_path / "o"),
                    cache_enabled=False, max_concurrent=3)
    assets = e.process_storyboard(sb, KB)

    assert len(assets) == 6
    # Order preserved: asset i corresponds to panel_i.
    for i, a in enumerate(assets):
        assert a["panel_id"] == f"panel_{i:03d}"
    assert provider.calls == 6


def test_parallel_actually_runs_concurrently(tmp_path):
    provider = CountingProvider(latency=0.1)
    sb = _make_storyboard(4)
    e = ImageEngine(provider, output_dir=str(tmp_path / "o"),
                    cache_enabled=False, max_concurrent=3)
    e.process_storyboard(sb, KB)
    # With 3 workers and latency, more than one request overlaps.
    assert provider.max_in_flight >= 2


def test_parallel_respects_max_concurrent(tmp_path):
    provider = CountingProvider(latency=0.1)
    sb = _make_storyboard(6)
    e = ImageEngine(provider, output_dir=str(tmp_path / "o"),
                    cache_enabled=False, max_concurrent=2)
    e.process_storyboard(sb, KB)
    assert provider.max_in_flight <= 2


def test_partial_failure_is_surfaced(tmp_path):
    provider = FailingOnePanelProvider(fail_on="panel 2")
    sb = _make_storyboard(5)
    e = ImageEngine(provider, output_dir=str(tmp_path / "o"),
                    cache_enabled=False, max_concurrent=3, max_retries=1)
    with pytest.raises(Exception):
        e.process_storyboard(sb, KB)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
