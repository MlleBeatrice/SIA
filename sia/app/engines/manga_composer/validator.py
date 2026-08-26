"""
Manga Composer — Validator.

Validates inputs and outputs of the composition process.
"""

import logging
from pathlib import Path

logger = logging.getLogger("sia.engines.manga_composer.validator")


def validate_composition_inputs(storyboard: dict, assets: list,
                                knowledge_base: dict) -> list:
    """
    Validate inputs before composing pages.

    Checks:
    - Storyboard has pages/panels
    - Assets exist for panels
    - Knowledge refs valid
    """
    errors = []

    pages = storyboard.get("pages", [])
    if not pages:
        errors.append("Storyboard has no pages.")
        return errors

    # Build asset map
    asset_map = {a.get("panel_id"): a for a in assets}
    kb_ids = {e["id"] for e in knowledge_base.get("knowledge_elements", [])}

    for page in pages:
        for panel in page.get("panels", []):
            pid = panel.get("id", "unknown")

            # Check asset exists
            if pid not in asset_map:
                errors.append(f"Panel '{pid}': no image asset found.")

            # Check asset file exists
            asset = asset_map.get(pid)
            if asset:
                fp = asset.get("file_path")
                if fp and not Path(fp).exists():
                    errors.append(f"Panel '{pid}': asset file not found at '{fp}'.")

            # Check knowledge refs
            for ref in panel.get("knowledge_refs", []):
                if ref not in kb_ids:
                    errors.append(f"Panel '{pid}': knowledge_ref '{ref}' not in KnowledgeBase.")

    return errors


def validate_manga_pages(manga_pages: dict) -> list:
    """
    Validate the output MangaPages structure.
    """
    errors = []

    if "pages" not in manga_pages:
        errors.append("MangaPages missing 'pages'.")
        return errors

    pages = manga_pages["pages"]
    if not pages:
        errors.append("MangaPages has no pages.")

    for i, page in enumerate(pages):
        prefix = f"Page [{i}]"
        if not page.get("file_path"):
            errors.append(f"{prefix}: missing file_path.")
        elif not Path(page["file_path"]).exists():
            errors.append(f"{prefix}: file not found at '{page['file_path']}'.")

        dims = page.get("dimensions", {})
        if dims.get("width", 0) <= 0 or dims.get("height", 0) <= 0:
            errors.append(f"{prefix}: invalid dimensions.")

    # Check export
    export = manga_pages.get("export", {})
    pdf_path = export.get("pdf_path")
    if pdf_path and not Path(pdf_path).exists():
        errors.append(f"PDF not found at '{pdf_path}'.")

    return errors


def validate_output_path(output_dir: str) -> list:
    """Security: ensure output path is safe."""
    errors = []
    path = Path(output_dir)

    # No path traversal
    try:
        resolved = path.resolve()
        if ".." in str(path):
            errors.append(f"Output path contains '..': {output_dir}")
    except Exception as e:
        errors.append(f"Invalid output path: {e}")

    return errors
