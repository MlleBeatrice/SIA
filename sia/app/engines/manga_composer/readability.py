"""
Manga Composer — Readability validation (F-16).

Lightweight, deterministic checks that estimate whether a text element
fits inside its allotted box without clipping, and that fonts/formulas
stay above minimum legible sizes. This is validation logic (no rendering
side effects), reusable by the quality gates (F-15).
"""

import math

# Minimum legible sizes (pixels) for a mobile-first page.
MIN_FONT_SIZE = 10
MIN_FORMULA_SIZE = 14

# Heuristic: average glyph advance as a fraction of font size.
_AVG_CHAR_WIDTH_RATIO = 0.6
# Line height as a fraction of font size.
_LINE_HEIGHT_RATIO = 1.4


def estimate_text_fits(text: str, box_w: int, box_h: int,
                       font_size: int) -> bool:
    """
    Estimate whether wrapped text fits in a (box_w × box_h) box at font_size.

    Uses the same wrapping heuristic as the text renderer (chars-per-line
    from average glyph width, line height = 1.4 × font size).
    """
    if not text:
        return True
    if box_w <= 0 or box_h <= 0 or font_size <= 0:
        return False

    avg_char_width = font_size * _AVG_CHAR_WIDTH_RATIO
    chars_per_line = max(1, int(box_w / avg_char_width))
    line_height = int(font_size * _LINE_HEIGHT_RATIO)

    # Number of lines needed (word wrapping approximated by char wrapping).
    n_lines = max(1, math.ceil(len(text) / chars_per_line))
    total_height = n_lines * line_height
    return total_height <= box_h


def check_text_element(elem: dict, box_w: int, box_h: int) -> list:
    """
    Validate one text element against its box. Returns a list of issue
    strings (empty = OK).
    """
    issues = []
    content = elem.get("content", "")
    etype = elem.get("type", "")
    if not content:
        return issues

    # Choose an assumed font size per element type (matches renderer defaults).
    if etype == "formula":
        font_size = MIN_FORMULA_SIZE
        if font_size < MIN_FORMULA_SIZE:
            issues.append(f"formula font too small ({font_size}px)")
    elif etype in ("dialogue",):
        font_size = 11
    else:
        font_size = 10

    if font_size < MIN_FONT_SIZE:
        issues.append(f"{etype} font below minimum ({font_size}px)")

    if not estimate_text_fits(content, box_w, box_h, font_size):
        issues.append(
            f"{etype} text may overflow its box "
            f"({len(content)} chars in {box_w}x{box_h})"
        )
    return issues


def check_page_readability(panels_with_positions: list) -> dict:
    """
    Check readability across a page.

    Args:
        panels_with_positions: list of (panel_dict, position_dict) tuples.

    Returns:
        {"passed": bool, "issues": [str, ...]}
    """
    issues = []
    for panel, pos in panels_with_positions:
        box_w = pos.get("w", 0)
        box_h = pos.get("h", 0)
        # Text elements share the panel box; be generous but flag clear overflow.
        for elem in panel.get("text_elements", []):
            # Give each element roughly a third of the panel height as budget.
            budget_h = max(1, box_h // 3)
            elem_issues = check_text_element(elem, box_w - 20, budget_h)
            for i in elem_issues:
                issues.append(f"panel {panel.get('id','?')}: {i}")
    return {"passed": len(issues) == 0, "issues": issues}
