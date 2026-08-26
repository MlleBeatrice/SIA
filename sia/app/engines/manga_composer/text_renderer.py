"""
Manga Composer — Text Renderer.

Handles text wrapping, sizing, and rendering onto PIL images.
Supports French Unicode characters.
"""

import textwrap
from PIL import Image, ImageDraw, ImageFont


# Try to load a reasonable font, fall back to default
def get_font(size: int = 14, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Get a font, trying system fonts then falling back to default."""
    font_candidates = [
        "arial.ttf", "Arial.ttf",
        "DejaVuSans.ttf", "DejaVuSans-Bold.ttf",
        "LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    if bold:
        font_candidates = [
            "arialbd.ttf", "Arial Bold.ttf",
            "DejaVuSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ] + font_candidates

    for font_path in font_candidates:
        try:
            return ImageFont.truetype(font_path, size)
        except (OSError, IOError):
            continue

    # Fallback to default
    return ImageFont.load_default()


def render_text_block(draw: ImageDraw.Draw, text: str,
                      x: int, y: int, max_width: int, max_height: int,
                      font_size: int = 14, color: str = "black",
                      bold: bool = False, align: str = "left") -> int:
    """
    Render a text block with automatic wrapping.

    Args:
        draw: PIL ImageDraw object.
        text: Text to render (supports French Unicode).
        x, y: Top-left position.
        max_width: Maximum width for text wrapping.
        max_height: Maximum height available.
        font_size: Font size in pixels.
        color: Text color.
        bold: Whether to use bold font.
        align: Text alignment (left, center, right).

    Returns:
        The actual height used by the rendered text.
    """
    font = get_font(font_size, bold)

    # Calculate characters per line based on average char width
    avg_char_width = font_size * 0.6
    chars_per_line = max(10, int(max_width / avg_char_width))

    # Wrap text
    lines = textwrap.wrap(text, width=chars_per_line)
    if not lines:
        return 0

    line_height = int(font_size * 1.4)
    total_height = len(lines) * line_height

    # If text doesn't fit, try smaller font
    if total_height > max_height and font_size > 10:
        return render_text_block(
            draw, text, x, y, max_width, max_height,
            font_size=font_size - 2, color=color, bold=bold, align=align
        )

    # Render each line
    current_y = y
    for line in lines:
        if current_y + line_height > y + max_height:
            break  # Don't overflow

        # Calculate x position for alignment
        try:
            bbox = font.getbbox(line)
            text_width = bbox[2] - bbox[0]
        except Exception:
            text_width = len(line) * avg_char_width

        if align == "center":
            line_x = x + (max_width - text_width) // 2
        elif align == "right":
            line_x = x + max_width - text_width
        else:
            line_x = x

        draw.text((line_x, current_y), line, font=font, fill=color)
        current_y += line_height

    return current_y - y
