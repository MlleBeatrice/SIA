"""
Manga Composer — Layout templates (F-06).

Produces panel positions (x, y, w, h) for a page given a layout intent.
All templates guarantee:
- positions stay within the usable page area (margins respected),
- panels do not overlap,
- exactly one position per panel (order preserved).

GRID is the safe default/fallback. Named templates add visual hierarchy
(hero panels, splashes, horizontal/vertical stacks). When a named template
cannot fit the given number of panels, we fall back to GRID.
"""

import logging

logger = logging.getLogger("sia.engines.manga_composer.layouts")

# Supported layout template names.
LAYOUT_GRID = "grid"
LAYOUT_FULL_WIDTH = "full_width"
LAYOUT_HERO = "hero"
LAYOUT_TWO_HORIZONTAL = "two_horizontal"
LAYOUT_TWO_VERTICAL = "two_vertical"
LAYOUT_THREE_PANEL = "three_panel"
LAYOUT_SPLASH = "splash"

KNOWN_LAYOUTS = {
    LAYOUT_GRID, LAYOUT_FULL_WIDTH, LAYOUT_HERO, LAYOUT_TWO_HORIZONTAL,
    LAYOUT_TWO_VERTICAL, LAYOUT_THREE_PANEL, LAYOUT_SPLASH,
}


def _rect(x, y, w, h):
    return {"x": int(x), "y": int(y), "w": int(max(1, w)), "h": int(max(1, h))}


def compute_positions(panels: list, page_data: dict,
                      page_width: int, page_height: int,
                      margin: int = 24, gap: int = 14) -> list:
    """
    Compute non-overlapping panel positions for a page.

    Args:
        panels: list of panels (only the count is used here).
        page_data: page dict; layout intent read from page_data["layout"].
        page_width/page_height: page pixel dimensions.
        margin: outer page margin.
        gap: gap between panels.

    Returns:
        A list of {x, y, w, h} dicts, one per panel, in panel order.
    """
    n = len(panels)
    if n == 0:
        return []

    layout = page_data.get("layout", {}) or {}
    layout_type = str(layout.get("type", LAYOUT_GRID)).lower()

    usable_x = margin
    usable_y = margin
    usable_w = page_width - 2 * margin
    usable_h = page_height - 2 * margin

    # Dispatch to a named template when it fits the panel count.
    try:
        if layout_type == LAYOUT_SPLASH or n == 1:
            return _splash(n, usable_x, usable_y, usable_w, usable_h)
        if layout_type == LAYOUT_HERO and n >= 2:
            return _hero(n, usable_x, usable_y, usable_w, usable_h, gap)
        if layout_type == LAYOUT_FULL_WIDTH:
            return _full_width(n, usable_x, usable_y, usable_w, usable_h, gap)
        if layout_type == LAYOUT_TWO_HORIZONTAL and n == 2:
            return _two_horizontal(usable_x, usable_y, usable_w, usable_h, gap)
        if layout_type == LAYOUT_TWO_VERTICAL and n == 2:
            return _two_vertical(usable_x, usable_y, usable_w, usable_h, gap)
        if layout_type == LAYOUT_THREE_PANEL and n == 3:
            return _three_panel(usable_x, usable_y, usable_w, usable_h, gap)
    except Exception as e:  # never fail composition on a layout quirk
        logger.warning("Layout '%s' failed (%s) — falling back to grid", layout_type, e)

    # Default / fallback: grid.
    cols = int(layout.get("columns", 2)) or 2
    rows = int(layout.get("rows", 0)) or 0
    return _grid(n, usable_x, usable_y, usable_w, usable_h, gap, cols, rows)


# ============================================================
# Templates
# ============================================================

def _grid(n, x0, y0, w, h, gap, cols, rows):
    cols = max(1, cols)
    if rows <= 0:
        rows = max(1, (n + cols - 1) // cols)
    panel_w = (w - (cols - 1) * gap) // cols
    panel_h = (h - (rows - 1) * gap) // rows
    positions = []
    for idx in range(n):
        col = idx % cols
        row = idx // cols
        x = x0 + col * (panel_w + gap)
        y = y0 + row * (panel_h + gap)
        positions.append(_rect(x, y, panel_w, panel_h))
    return positions


def _splash(n, x0, y0, w, h):
    """Single full-page panel (extra panels stack, but n is expected == 1)."""
    return [_rect(x0, y0, w, h) for _ in range(max(1, n))][:n] or [_rect(x0, y0, w, h)]


def _full_width(n, x0, y0, w, h, gap):
    """N stacked full-width horizontal bands."""
    band_h = (h - (n - 1) * gap) // n
    positions = []
    for i in range(n):
        y = y0 + i * (band_h + gap)
        positions.append(_rect(x0, y, w, band_h))
    return positions


def _hero(n, x0, y0, w, h, gap):
    """
    One large 'hero' panel on top (~55% height), remaining panels in a
    grid row/grid below.
    """
    hero_h = int(h * 0.55)
    positions = [_rect(x0, y0, w, hero_h)]

    rest = n - 1
    below_y = y0 + hero_h + gap
    below_h = h - hero_h - gap
    if rest <= 0:
        return positions

    cols = min(rest, 3)
    rows = max(1, (rest + cols - 1) // cols)
    panel_w = (w - (cols - 1) * gap) // cols
    panel_h = (below_h - (rows - 1) * gap) // rows
    for idx in range(rest):
        col = idx % cols
        row = idx // cols
        x = x0 + col * (panel_w + gap)
        y = below_y + row * (panel_h + gap)
        positions.append(_rect(x, y, panel_w, panel_h))
    return positions


def _two_horizontal(x0, y0, w, h, gap):
    """Two panels stacked vertically (top/bottom)."""
    panel_h = (h - gap) // 2
    return [
        _rect(x0, y0, w, panel_h),
        _rect(x0, y0 + panel_h + gap, w, panel_h),
    ]


def _two_vertical(x0, y0, w, h, gap):
    """Two panels side by side (left/right)."""
    panel_w = (w - gap) // 2
    return [
        _rect(x0, y0, panel_w, h),
        _rect(x0 + panel_w + gap, y0, panel_w, h),
    ]


def _three_panel(x0, y0, w, h, gap):
    """One tall panel left, two stacked panels right."""
    left_w = (w - gap) // 2
    right_w = w - left_w - gap
    right_h = (h - gap) // 2
    return [
        _rect(x0, y0, left_w, h),
        _rect(x0 + left_w + gap, y0, right_w, right_h),
        _rect(x0 + left_w + gap, y0 + right_h + gap, right_w, right_h),
    ]
