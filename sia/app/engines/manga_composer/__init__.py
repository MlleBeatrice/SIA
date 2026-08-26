"""
Manga Composer — Assembles illustrations + structured text into final manga pages.

The Manga Composer physically integrates text (dialogues, definitions,
formulas, narration) into the illustration images to produce the final
readable manga pages.

Technology: Pillow for composition, matplotlib for formula rendering.
"""

from app.engines.manga_composer.engine import MangaComposer

__all__ = ["MangaComposer"]
