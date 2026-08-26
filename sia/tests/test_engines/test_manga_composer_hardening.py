"""
Manga Composer Hardening Tests — F-04 (no image deformation).

Verifies that fitting an illustration into a panel box preserves aspect
ratio (cover + center-crop) instead of stretching it to the box.
"""

import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.engines.manga_composer.engine import _fit_cover


def test_fit_cover_exact_target_size():
    img = Image.new("RGB", (800, 400), "white")
    out = _fit_cover(img, 200, 200)
    assert out.size == (200, 200)


def test_fit_cover_preserves_aspect_no_stretch():
    # A wide image (2:1) fit into a square box.
    # A distinctive marker helps ensure content is not squashed: draw a
    # centered vertical line; after cover-crop it must remain vertical.
    img = Image.new("RGB", (400, 200), "white")
    # Fill left half black, right half white → sharp vertical edge at x=200.
    for x in range(200):
        for y in range(200):
            img.putpixel((x, y), (0, 0, 0))

    out = _fit_cover(img, 100, 100)
    assert out.size == (100, 100)

    # cover scale = max(100/400, 100/200) = 0.5 → resized to (200,100),
    # then center-crop to (100,100): keeps x in [50,150) of the resized,
    # i.e. original edge at x=200 → resized x=100 → cropped x=50.
    # Left column should be black, right column white.
    left_pixel = out.getpixel((10, 50))
    right_pixel = out.getpixel((90, 50))
    assert left_pixel == (0, 0, 0)
    assert right_pixel == (255, 255, 255)


def test_fit_cover_tall_image_into_wide_box():
    img = Image.new("RGB", (200, 800), "white")
    out = _fit_cover(img, 400, 100)
    assert out.size == (400, 100)


def test_fit_cover_same_ratio_is_clean_scale():
    img = Image.new("RGB", (1000, 1000), "white")
    out = _fit_cover(img, 250, 250)
    assert out.size == (250, 250)


def test_fit_cover_handles_degenerate_size():
    img = Image.new("RGB", (10, 10), "white")
    out = _fit_cover(img, 0, 0)
    # target clamped to >=1
    assert out.size == (1, 1)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
