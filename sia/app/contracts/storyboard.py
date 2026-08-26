"""
Data Contract: Storyboard

This is the output of the Storyboard Engine.
It provides structured visual instructions for the Image Engine and Manga Composer.

The Storyboard does NOT contain generated images.
The Storyboard does NOT contain final rendered text.
It provides the structured description needed to produce them.
"""

# Schema version for future evolution
SCHEMA_VERSION = "1.0.0"

# Valid shot types
VALID_SHOT_TYPES = [
    "establishing",
    "wide",
    "medium",
    "close_up",
    "extreme_close_up",
    "over_shoulder",
    "two_shot",
]

# Valid camera angles
VALID_CAMERA_ANGLES = [
    "eye_level",
    "low_angle",
    "high_angle",
    "bird_eye",
    "dutch_angle",
]

# Valid text element types (for Manga Composer)
VALID_TEXT_ELEMENT_TYPES = [
    "dialogue",
    "narration",
    "definition",
    "formula",
    "annotation",
    "title",
]

# Valid position hints for text placement
VALID_POSITION_HINTS = [
    "top_left", "top_center", "top_right",
    "center_left", "center", "center_right",
    "bottom_left", "bottom_center", "bottom_right",
]

# Valid layout types
VALID_LAYOUT_TYPES = [
    "grid",         # Regular grid (columns × rows)
    "asymmetric",   # One large + several small
    "full_page",    # Splash page (single panel)
    "horizontal",   # Horizontal strip
    "free",         # Absolute positioning
]

# Standard negative prompt elements (text must never be in images)
STANDARD_NEGATIVE_PROMPT = (
    "text, typography, letters, words, subtitles, speech bubbles, "
    "equations, formulas, watermark, logo, signature"
)
