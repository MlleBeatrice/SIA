"""
Layout & Format Hardening Tests — F-05 (mobile 2:3), F-06 (dynamic layouts).

Verifies:
- default page format is mobile-first portrait ~2:3;
- every layout template produces one position per panel, within page bounds,
  and non-overlapping.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.contracts.manga_pages import DEFAULT_PAGE_WIDTH, DEFAULT_PAGE_HEIGHT
from app.engines.manga_composer.layouts import (
    compute_positions,
    KNOWN_LAYOUTS,
    LAYOUT_GRID, LAYOUT_HERO, LAYOUT_SPLASH, LAYOUT_FULL_WIDTH,
    LAYOUT_TWO_HORIZONTAL, LAYOUT_TWO_VERTICAL, LAYOUT_THREE_PANEL,
)

W, H = DEFAULT_PAGE_WIDTH, DEFAULT_PAGE_HEIGHT
MARGIN = 24


def _panels(n):
    return [{"id": f"p{i}"} for i in range(n)]


def _within_bounds(pos):
    return (pos["x"] >= 0 and pos["y"] >= 0
            and pos["x"] + pos["w"] <= W
            and pos["y"] + pos["h"] <= H)


def _overlap(a, b):
    return not (a["x"] + a["w"] <= b["x"] or b["x"] + b["w"] <= a["x"]
                or a["y"] + a["h"] <= b["y"] or b["y"] + b["h"] <= a["y"])


def _no_overlaps(positions):
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            if _overlap(positions[i], positions[j]):
                return False
    return True


# ============================================================
# F-05: mobile-first format
# ============================================================

def test_default_format_is_mobile_portrait():
    ratio = DEFAULT_PAGE_HEIGHT / DEFAULT_PAGE_WIDTH
    # Portrait and close to 2:3 (ratio ~1.5).
    assert DEFAULT_PAGE_HEIGHT > DEFAULT_PAGE_WIDTH
    assert abs(ratio - 1.5) < 0.05


# ============================================================
# F-06: dynamic layouts
# ============================================================

@pytest.mark.parametrize("layout_type,n", [
    (LAYOUT_GRID, 4),
    (LAYOUT_FULL_WIDTH, 3),
    (LAYOUT_HERO, 4),
    (LAYOUT_TWO_HORIZONTAL, 2),
    (LAYOUT_TWO_VERTICAL, 2),
    (LAYOUT_THREE_PANEL, 3),
    (LAYOUT_SPLASH, 1),
])
def test_layout_valid_positions(layout_type, n):
    page_data = {"layout": {"type": layout_type}}
    positions = compute_positions(_panels(n), page_data, W, H, margin=MARGIN)
    assert len(positions) == n
    for p in positions:
        assert _within_bounds(p), f"{layout_type} out of bounds: {p}"
        assert p["w"] > 0 and p["h"] > 0
    assert _no_overlaps(positions), f"{layout_type} has overlapping panels"


def test_single_panel_is_splash_like():
    positions = compute_positions(_panels(1), {"layout": {"type": "grid"}}, W, H, margin=MARGIN)
    assert len(positions) == 1
    p = positions[0]
    # A single panel should span most of the usable width.
    assert p["w"] >= W - 2 * MARGIN - 2


def test_hero_panel_is_largest():
    positions = compute_positions(_panels(4), {"layout": {"type": LAYOUT_HERO}}, W, H, margin=MARGIN)
    hero = positions[0]
    areas = [p["w"] * p["h"] for p in positions]
    assert hero["w"] * hero["h"] == max(areas)


def test_unknown_layout_falls_back_to_grid():
    positions = compute_positions(_panels(4), {"layout": {"type": "banana"}}, W, H, margin=MARGIN)
    assert len(positions) == 4
    assert _no_overlaps(positions)


def test_empty_page_returns_no_positions():
    assert compute_positions([], {"layout": {}}, W, H) == []


def test_known_layouts_set_complete():
    assert {LAYOUT_GRID, LAYOUT_HERO, LAYOUT_SPLASH}.issubset(KNOWN_LAYOUTS)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
