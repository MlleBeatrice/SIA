"""
Data Contract: MangaPages

Output of the Manga Composer. Represents the final rendered manga
with text physically integrated into the images.
"""

SCHEMA_VERSION = "1.0.0"

# Default page dimensions — mobile-first portrait, ratio 2:3 (F-05).
# Manga are read primarily on phones; a 2:3 portrait reads far better than
# the old print-oriented A4 (~1:1.41). Kept configurable via MangaComposer.
DEFAULT_PAGE_WIDTH = 1080
DEFAULT_PAGE_HEIGHT = 1620

# Legacy print (A4-ish) dimensions, available for callers that need print.
PRINT_PAGE_WIDTH = 1240
PRINT_PAGE_HEIGHT = 1754

# Bubble styles
VALID_BUBBLE_STYLES = ["speech", "thought", "shout"]
