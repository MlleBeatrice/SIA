"""
Image Engine — Prompt Builder.

Transforms a storyboard panel into an image generation prompt.
The prompt describes ONLY visual elements — never text/formulas.
"""

import hashlib
import json
import logging

from app.characters import CHARACTER_BIBLE, get_visual_dna, get_stable_seed
from app.contracts.storyboard import STANDARD_NEGATIVE_PROMPT

logger = logging.getLogger("sia.engines.image_engine.prompt_builder")

# Default style profile for SIA manga
DEFAULT_STYLE = {
    "name": "educational_manga",
    "description": "Clean, expressive educational manga style",
    "visual_rules": "manga art style, clean lines, expressive characters, educational setting, vibrant colors, dynamic composition",
    "negative_rules": STANDARD_NEGATIVE_PROMPT,
}


def build_image_prompt(panel: dict, character_bible: dict = None,
                       style: dict = None) -> str:
    """
    Build an image generation prompt from a storyboard panel.

    The prompt contains ONLY visual descriptions.
    NO text, formulas, letters, or typography.

    Args:
        panel: A storyboard panel dictionary.
        character_bible: Character reference data.
        style: Style profile override.

    Returns:
        A prompt string for the image provider.
    """
    bible = character_bible or CHARACTER_BIBLE
    style_profile = style or DEFAULT_STYLE
    parts = []

    # Visual description (already cleaned by Storyboard Engine)
    visual = panel.get("visual_description", "")
    if visual:
        parts.append(visual)

    # Characters: always inject the CANONICAL visual DNA (F-09) so a character
    # looks identical across every panel. Only expression/pose vary per panel.
    for char in panel.get("characters", []):
        cid = char.get("character_id", "")
        dna = get_visual_dna(cid, bible)
        if dna:
            expression = char.get("expression", "neutral")
            pose = char.get("pose", "")
            detail = f"{dna}, {expression} expression"
            if pose:
                detail += f", {pose}"
            parts.append(detail)

    # Background/environment
    bg = panel.get("background", "")
    if bg:
        parts.append(f"Setting: {bg}")

    # Shot type and camera angle
    shot = panel.get("shot_type", "medium")
    angle = panel.get("camera_angle", "eye_level")
    parts.append(f"{shot} shot, {angle} angle")

    # Style
    parts.append(style_profile.get("visual_rules", ""))

    return ". ".join(p for p in parts if p)


def select_panel_seed(panel: dict, character_bible: dict = None):
    """
    Choose a stable seed for a panel (F-09).

    Uses the stable seed of the first character present in the panel, which
    nudges the provider toward a consistent rendering of that character.
    Returns None when no character has a stable seed (provider default).
    """
    bible = character_bible or CHARACTER_BIBLE
    for char in panel.get("characters", []):
        seed = get_stable_seed(char.get("character_id", ""), bible)
        if seed is not None:
            return seed
    return None


def build_negative_prompt(panel: dict = None, style: dict = None) -> str:
    """
    Build the negative prompt.
    Always excludes text, formulas, typography.
    """
    style_profile = style or DEFAULT_STYLE
    return style_profile.get("negative_rules", STANDARD_NEGATIVE_PROMPT)


def compute_prompt_fingerprint(
    panel: dict,
    style: dict = None,
    *,
    prompt: str = None,
    negative_prompt: str = None,
    provider: str = None,
    model: str = None,
    width: int = None,
    height: int = None,
) -> str:
    """
    Compute a deterministic fingerprint for a full generation request.

    The fingerprint MUST change when any input that affects the produced
    image changes. This is the cache key (F-02/F-03): it therefore includes
    the resolved prompt, negative prompt, provider, model, dimensions and
    style — not only the panel's structural fields.

    Args:
        panel: A storyboard panel dictionary.
        style: Style profile (name is included).
        prompt: The resolved positive prompt actually sent to the provider.
                If omitted, falls back to the panel's structural fields.
        negative_prompt: The resolved negative prompt.
        provider: Provider identifier (e.g. "imole").
        model: Model identifier.
        width: Output width in pixels.
        height: Output height in pixels.

    Returns:
        A 16-char hex fingerprint.
    """
    style_profile = style or DEFAULT_STYLE
    data = {
        # Structural panel fields (kept for backward stability when the
        # resolved prompt is not provided).
        "visual_description": panel.get("visual_description", ""),
        "characters": panel.get("characters", []),
        "background": panel.get("background", ""),
        "shot_type": panel.get("shot_type", ""),
        "camera_angle": panel.get("camera_angle", ""),
        # Full generation inputs (F-03): any change here must invalidate cache.
        "style": style_profile.get("name", ""),
        "prompt": prompt or "",
        "negative_prompt": negative_prompt or "",
        "provider": provider or "",
        "model": model or "",
        "width": width or 0,
        "height": height or 0,
    }
    serialized = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode()).hexdigest()[:16]
