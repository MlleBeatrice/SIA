"""
Manga Composer — Main engine.

Assembles storyboard panels + generated illustrations + structured text
into final manga pages with text physically integrated.

Pipeline position:
    Storyboard + ImageAssets + KnowledgeBase → [Manga Composer] → MangaPages
"""

import json
import logging
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw

from app.contracts.manga_pages import DEFAULT_PAGE_WIDTH, DEFAULT_PAGE_HEIGHT
from app.engines.manga_composer.layouts import compute_positions
from app.engines.manga_composer.text_renderer import render_text_block, get_font
from app.engines.manga_composer.bubble_renderer import draw_bubble
from app.engines.manga_composer.formula_renderer import render_formula
from app.engines.manga_composer.validator import (
    validate_composition_inputs,
    validate_manga_pages,
    validate_output_path,
)
from app.engines.manga_composer.exceptions import (
    ComposerError,
    ComposerValidationError,
    RenderingError,
)

logger = logging.getLogger("sia.engines.manga_composer")


def _fit_cover(img: "Image.Image", target_w: int, target_h: int) -> "Image.Image":
    """
    Resize an image to exactly (target_w, target_h) WITHOUT distortion (F-04).

    Strategy: scale to cover the target box preserving aspect ratio, then
    center-crop the overflow. Characters keep their proportions; only image
    edges may be trimmed (controlled, acceptable).
    """
    target_w = max(1, int(target_w))
    target_h = max(1, int(target_h))
    src_w, src_h = img.size
    if src_w <= 0 or src_h <= 0:
        return img.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Scale factor to cover the box (max of the two ratios).
    scale = max(target_w / src_w, target_h / src_h)
    new_w = max(target_w, int(round(src_w * scale)))
    new_h = max(target_h, int(round(src_h * scale)))
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # Center-crop to the target box.
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


class MangaComposer:
    """
    Composes final manga pages from storyboard + illustrations + text.

    Usage:
        composer = MangaComposer(output_dir="data/output/pages")
        manga_pages = composer.compose(storyboard, assets, knowledge_base)
    """

    def __init__(self, output_dir: str = "data/output/pages",
                 page_width: int = DEFAULT_PAGE_WIDTH,
                 page_height: int = DEFAULT_PAGE_HEIGHT):
        """
        Initialize the Manga Composer.

        Args:
            output_dir: Directory for output files.
            page_width: Default page width in pixels.
            page_height: Default page height in pixels.
        """
        path_errors = validate_output_path(output_dir)
        if path_errors:
            raise ComposerError(f"Invalid output path: {path_errors}")

        self.output_dir = Path(output_dir)
        self.page_width = page_width
        self.page_height = page_height

    def compose(self, storyboard: dict, assets: list,
                knowledge_base: dict) -> dict:
        """
        Compose all manga pages from the storyboard.

        Args:
            storyboard: The validated Storyboard.
            assets: List of ImageAsset dictionaries from Image Engine.
            knowledge_base: For traceability and formula data.

        Returns:
            A MangaPages dictionary.

        Raises:
            ComposerValidationError: If inputs are invalid.
            RenderingError: If rendering fails.
        """
        # Validate inputs
        errors = validate_composition_inputs(storyboard, assets, knowledge_base)
        if errors:
            # Only raise on critical (missing pages), warn on missing assets
            critical = [e for e in errors if "no pages" in e.lower()]
            if critical:
                raise ComposerValidationError(
                    "Composition input validation failed.", errors=errors
                )
            for e in errors:
                logger.warning("Input warning: %s", e)

        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Build asset map
        asset_map = {a.get("panel_id"): a for a in assets}
        ke_map = {e["id"]: e for e in knowledge_base.get("knowledge_elements", [])}

        pages_output = []
        all_knowledge_refs = set()

        sb_pages = storyboard.get("pages", [])
        logger.info("Composing %d pages...", len(sb_pages))

        for page_data in sb_pages:
            page_num = page_data.get("page_number", len(pages_output) + 1)
            logger.info("  Composing page %d...", page_num)

            page_img = self._compose_page(page_data, asset_map, ke_map)

            # Save page
            filename = f"page_{page_num:03d}.png"
            file_path = self.output_dir / filename
            page_img.save(str(file_path), "PNG")

            # Collect knowledge refs
            page_krefs = set()
            for panel in page_data.get("panels", []):
                for ref in panel.get("knowledge_refs", []):
                    page_krefs.add(ref)
                    all_knowledge_refs.add(ref)

            pages_output.append({
                "page_number": page_num,
                "file_path": str(file_path),
                "format": "png",
                "dimensions": {"width": self.page_width, "height": self.page_height},
                "knowledge_refs": list(page_krefs),
            })

        # Export PDF
        pdf_path = self._export_pdf(pages_output)

        # Build coverage report
        all_kb_ids = {e["id"] for e in knowledge_base.get("knowledge_elements", [])}
        critical_high = {
            e["id"] for e in knowledge_base.get("knowledge_elements", [])
            if e["importance"] in ("critical", "high")
        }
        missing = [kid for kid in critical_high if kid not in all_knowledge_refs]

        coverage_report = {
            "total_elements": len(all_kb_ids),
            "covered_elements": len(all_knowledge_refs),
            "missing_elements": missing,
            "coverage_percentage": round(
                len(all_knowledge_refs) / max(len(all_kb_ids), 1) * 100, 1
            ),
        }

        manga_pages = {
            "version": "1.0.0",
            "pages": pages_output,
            "export": {
                "pdf_path": str(pdf_path) if pdf_path else None,
                "image_paths": [p["file_path"] for p in pages_output],
            },
            "coverage_report": coverage_report,
        }

        logger.info(
            "Composition complete: %d pages, coverage %.1f%%",
            len(pages_output), coverage_report["coverage_percentage"]
        )

        return manga_pages

    def _compose_page(self, page_data: dict, asset_map: dict,
                      ke_map: dict) -> Image.Image:
        """Compose a single page image."""
        page = Image.new("RGB", (self.page_width, self.page_height), "white")
        draw = ImageDraw.Draw(page)

        panels = page_data.get("panels", [])
        if not panels:
            return page

        # Calculate panel positions (simple grid layout)
        positions = self._calculate_panel_positions(panels, page_data)

        # Z-index layers: 1=illustration, 2=narration, 3=definitions, 4=formulas, 5=bubbles
        for i, panel in enumerate(panels):
            pos = positions[i]
            pid = panel.get("id", "")

            # Layer 1: Place illustration
            asset = asset_map.get(pid)
            if asset and asset.get("file_path") and Path(asset["file_path"]).exists():
                try:
                    ill = Image.open(asset["file_path"]).convert("RGB")
                    # F-04: preserve aspect ratio (cover + center-crop) instead
                    # of a forced resize that stretches/squashes characters.
                    ill = _fit_cover(ill, pos["w"], pos["h"])
                    page.paste(ill, (pos["x"], pos["y"]))
                except Exception as e:
                    logger.warning("Could not place illustration for panel '%s': %s", pid, e)
                    # Draw placeholder
                    draw.rectangle([pos["x"], pos["y"], pos["x"] + pos["w"], pos["y"] + pos["h"]],
                                   fill="#f0f0f0", outline="black", width=1)
            else:
                # No asset — draw placeholder panel
                draw.rectangle([pos["x"], pos["y"], pos["x"] + pos["w"], pos["y"] + pos["h"]],
                               fill="#f0f0f0", outline="black", width=1)

            # Draw panel border
            draw.rectangle([pos["x"], pos["y"], pos["x"] + pos["w"], pos["y"] + pos["h"]],
                           outline="black", width=2)

        # Layer 2+: Render text elements (sorted by z-index/type priority)
        for i, panel in enumerate(panels):
            pos = positions[i]
            self._render_text_elements(page, panel, pos, ke_map)

        return page

    def _calculate_panel_positions(self, panels: list, page_data: dict) -> list:
        """
        Calculate positions for panels on the page (F-06).

        Delegates to the layout templates module, which supports visual
        hierarchy (hero, splash, stacks, three-panel) and falls back to a
        safe uniform grid. Positions are guaranteed within page bounds and
        non-overlapping.
        """
        return compute_positions(
            panels, page_data, self.page_width, self.page_height,
        )

    def _render_text_elements(self, page: Image.Image, panel: dict,
                              pos: dict, ke_map: dict):
        """Render all text elements for a panel."""
        draw = ImageDraw.Draw(page)
        text_elements = panel.get("text_elements", [])

        # Sort by type priority (narration first, then definitions, formulas, dialogues last)
        type_order = {"narration": 0, "title": 1, "definition": 2, "formula": 3, "dialogue": 4, "annotation": 5}
        sorted_elements = sorted(text_elements, key=lambda t: type_order.get(t.get("type", ""), 9))

        # Track vertical offset for stacking elements
        y_offset = 0

        for elem in sorted_elements:
            elem_type = elem.get("type", "")
            content = elem.get("content", "")
            if not content:
                continue

            if elem_type == "dialogue":
                # Render as speech bubble
                bx = pos["x"] + 10
                by = pos["y"] + 10 + y_offset
                bw = min(pos["w"] - 20, 250)
                bh = min(70, pos["h"] // 3)
                style = elem.get("style", "speech_bubble")
                bubble_style = "thought" if "thought" in style else "shout" if "shout" in style else "speech"
                draw_bubble(page, content, bx, by, bw, bh, style=bubble_style, font_size=11)
                y_offset += bh + 5

            elif elem_type == "narration":
                # Render narration box at top
                nx = pos["x"] + 5
                ny = pos["y"] + 5 + y_offset
                nw = pos["w"] - 10
                nh = min(40, pos["h"] // 5)
                draw.rectangle([nx, ny, nx + nw, ny + nh], fill="#ffffcc", outline="black", width=1)
                render_text_block(draw, content, nx + 4, ny + 4, nw - 8, nh - 8, font_size=10, color="#333333")
                y_offset += nh + 3

            elif elem_type == "definition":
                # Render definition box
                dx = pos["x"] + 10
                dy = pos["y"] + pos["h"] - 60 - y_offset
                dw = pos["w"] - 20
                dh = 55
                draw.rectangle([dx, dy, dx + dw, dy + dh], fill="#e8f4fd", outline="#2196F3", width=2)
                render_text_block(draw, content, dx + 5, dy + 5, dw - 10, dh - 10, font_size=10, color="#1a237e", bold=True)

            elif elem_type == "formula":
                # Render formula using formula_renderer
                source_id = elem.get("source_knowledge_id", "")
                ke = ke_map.get(source_id, {})
                latex = ke.get("content", {}).get("expression_latex", "")
                text_expr = content

                formula_img = render_formula(
                    expression_latex=latex,
                    expression_text=text_expr,
                    font_size=16,
                )

                # Place formula
                fx = pos["x"] + (pos["w"] - formula_img.width) // 2
                fy = pos["y"] + pos["h"] // 2 - formula_img.height // 2
                try:
                    page.paste(formula_img, (fx, fy), formula_img)
                except Exception:
                    page.paste(formula_img, (fx, fy))

            elif elem_type == "annotation":
                ax = pos["x"] + pos["w"] - 120
                ay = pos["y"] + pos["h"] - 25
                render_text_block(draw, content, ax, ay, 110, 20, font_size=9, color="#666666")

            elif elem_type == "title":
                tx = pos["x"] + 10
                ty = pos["y"] + 5
                render_text_block(draw, content, tx, ty, pos["w"] - 20, 30, font_size=16, bold=True, align="center")

    def _export_pdf(self, pages_output: list) -> Path:
        """Assemble page PNGs into a PDF using PyMuPDF."""
        if not pages_output:
            return None

        import fitz  # PyMuPDF

        pdf_dir = self.output_dir.parent / "pdf"
        pdf_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = pdf_dir / "manga_final.pdf"

        doc = fitz.open()
        for page_info in pages_output:
            img_path = page_info["file_path"]
            if not Path(img_path).exists():
                continue

            # Create page with image dimensions
            img = fitz.open(img_path)
            rect = img[0].rect
            pdf_page = doc.new_page(width=rect.width, height=rect.height)
            pdf_page.insert_image(rect, filename=img_path)
            img.close()

        doc.save(str(pdf_path))
        doc.close()

        logger.info("PDF exported: %s", pdf_path)
        return pdf_path

    def save_manifest(self, manga_pages: dict, output_path: str):
        """Save the MangaPages manifest."""
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(manga_pages, f, ensure_ascii=False, indent=2)
        logger.info("Manifest saved: %s", output_path)
