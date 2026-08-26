"""
SIA Character Bible — Six original characters for educational manga.

Each character has a narrative role and pedagogical function.
The Character Bible is the single source of truth for character identity.
"""

from app.characters.bible import (
    CHARACTER_BIBLE,
    get_character,
    get_all_character_ids,
    get_visual_dna,
    get_stable_seed,
)

__all__ = [
    "CHARACTER_BIBLE",
    "get_character",
    "get_all_character_ids",
    "get_visual_dna",
    "get_stable_seed",
]
