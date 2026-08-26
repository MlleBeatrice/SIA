"""
Image Engine — Validator.

Validates image assets and prompts before/after generation.
"""

import logging
from pathlib import Path

from app.characters import CHARACTER_BIBLE
from app.contracts.image_asset import VALID_IMAGE_FORMATS, VALID_STATUSES

logger = logging.getLogger("sia.engines.image_engine.validator")


def validate_panel_for_generation(panel: dict, knowledge_base: dict,
                                  character_bible: dict = None) -> list:
    """
    Validate a panel before generating its image.

    Checks:
    - Panel has required fields
    - Characters exist in Character Bible
    - Knowledge refs exist in KnowledgeBase
    - No formula text leaked into visual_description or image_prompt
    """
    errors = []
    bible = character_bible or CHARACTER_BIBLE

    # Required fields
    if not panel.get("id"):
        errors.append("Panel missing 'id'.")
    if not panel.get("visual_description") and not panel.get("image_prompt"):
        errors.append(f"Panel '{panel.get('id')}': no visual_description or image_prompt.")

    # Character validation
    for char in panel.get("characters", []):
        cid = char.get("character_id", "")
        if cid and cid not in bible:
            errors.append(
                f"Panel '{panel.get('id')}': character '{cid}' not in Character Bible."
            )

    # Knowledge refs validation
    kb_ids = {e["id"] for e in knowledge_base.get("knowledge_elements", [])}
    for ref in panel.get("knowledge_refs", []):
        if ref not in kb_ids:
            errors.append(
                f"Panel '{panel.get('id')}': knowledge_ref '{ref}' not in KnowledgeBase."
            )

    # Formula text protection
    formula_exprs = [
        (e["id"], e["content"]["expression_text"])
        for e in knowledge_base.get("knowledge_elements", [])
        if e["type"] == "formula" and e.get("content", {}).get("expression_text")
    ]

    prompt_text = (
        panel.get("image_prompt", "") + " " + panel.get("visual_description", "")
    )
    normalized_prompt = prompt_text.replace(" ", "").lower()

    for fid, expr in formula_exprs:
        normalized_expr = expr.replace(" ", "").lower()
        if normalized_expr in normalized_prompt:
            errors.append(
                f"Panel '{panel.get('id')}': formula '{fid}' ({expr}) "
                f"found in image prompt. Formulas must NOT be sent to Image Engine."
            )

    return errors


def validate_image_asset(asset: dict) -> list:
    """
    Validate a generated image asset.

    Checks:
    - Required fields present
    - Format valid
    - Dimensions positive
    - File accessible if file_path given
    """
    errors = []

    if not asset.get("asset_id"):
        errors.append("ImageAsset missing 'asset_id'.")
    if not asset.get("panel_id"):
        errors.append("ImageAsset missing 'panel_id'.")

    # Check image data exists
    has_data = asset.get("image_data") or asset.get("file_path")
    if not has_data:
        errors.append(f"ImageAsset '{asset.get('asset_id')}': no image_data or file_path.")

    # Format
    fmt = asset.get("format", "")
    if fmt and fmt not in VALID_IMAGE_FORMATS:
        errors.append(f"ImageAsset '{asset.get('asset_id')}': invalid format '{fmt}'.")

    # Dimensions
    w = asset.get("width", 0)
    h = asset.get("height", 0)
    if w <= 0 or h <= 0:
        errors.append(f"ImageAsset '{asset.get('asset_id')}': invalid dimensions {w}x{h}.")

    # File path check
    fp = asset.get("file_path")
    if fp and not Path(fp).exists():
        errors.append(f"ImageAsset '{asset.get('asset_id')}': file not found at '{fp}'.")

    # Provider
    if not asset.get("provider"):
        errors.append(f"ImageAsset '{asset.get('asset_id')}': missing 'provider'.")

    return errors
