"""
Manga Composer — Bubble Renderer.

Draws speech bubbles, thought bubbles, and shout bubbles
onto PIL images with text inside.
"""

from PIL import Image, ImageDraw
from app.engines.manga_composer.text_renderer import render_text_block, get_font


def draw_bubble(image: Image.Image, text: str, x: int, y: int,
                width: int, height: int, style: str = "speech",
                font_size: int = 12, z_index: int = 0) -> None:
    """
    Draw a speech/thought/shout bubble with text onto an image.

    Args:
        image: The PIL Image to draw on.
        text: The dialogue text.
        x, y: Top-left corner of the bubble.
        width, height: Bubble dimensions.
        style: "speech", "thought", or "shout".
        font_size: Text size inside bubble.
        z_index: Not used directly (handled by composition order).
    """
    draw = ImageDraw.Draw(image)

    # Padding inside the bubble
    padding = 8
    border_radius = 12

    if style == "thought":
        _draw_thought_bubble(draw, x, y, width, height, border_radius)
    elif style == "shout":
        _draw_shout_bubble(draw, x, y, width, height)
    else:
        _draw_speech_bubble(draw, x, y, width, height, border_radius)

    # Render text inside bubble
    text_x = x + padding
    text_y = y + padding
    text_w = width - 2 * padding
    text_h = height - 2 * padding

    render_text_block(
        draw, text, text_x, text_y, text_w, text_h,
        font_size=font_size, color="black", align="center"
    )


def _draw_speech_bubble(draw: ImageDraw.Draw, x: int, y: int,
                        w: int, h: int, r: int):
    """Draw a rounded rectangle speech bubble with white fill."""
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=r,
        fill="white",
        outline="black",
        width=2,
    )
    # Small tail triangle at bottom
    tail_x = x + w // 3
    draw.polygon([
        (tail_x, y + h),
        (tail_x + 10, y + h + 15),
        (tail_x + 20, y + h),
    ], fill="white", outline="black", width=1)


def _draw_thought_bubble(draw: ImageDraw.Draw, x: int, y: int,
                         w: int, h: int, r: int):
    """Draw a cloud-like thought bubble."""
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=r + 5,
        fill="white",
        outline="black",
        width=2,
    )
    # Small circles as tail
    draw.ellipse([x + w // 4, y + h, x + w // 4 + 10, y + h + 10],
                 fill="white", outline="black", width=1)
    draw.ellipse([x + w // 4 - 5, y + h + 10, x + w // 4 + 3, y + h + 18],
                 fill="white", outline="black", width=1)


def _draw_shout_bubble(draw: ImageDraw.Draw, x: int, y: int,
                       w: int, h: int):
    """Draw a spiky shout bubble."""
    # Simple approach: rectangle with pointed corners
    points = [
        (x + 5, y), (x + w // 3, y - 5), (x + 2 * w // 3, y - 3), (x + w - 5, y),
        (x + w, y + 5), (x + w + 3, y + h // 2), (x + w, y + h - 5),
        (x + w - 5, y + h), (x + 2 * w // 3, y + h + 3), (x + w // 3, y + h + 5), (x + 5, y + h),
        (x, y + h - 5), (x - 3, y + h // 2), (x, y + 5),
    ]
    draw.polygon(points, fill="white", outline="black", width=2)
