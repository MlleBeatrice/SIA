"""
Storyboard Engine — Main engine.

Transforms a Scenario into a structured Storyboard with visual panel
descriptions for the Image Engine and text placement for the Manga Composer.

Pipeline position:
    Story Engine → Scenario → [Storyboard Engine] → Storyboard
"""

import json
import logging
from datetime import datetime

from app.providers.llm.base import LLMProvider
from app.characters import CHARACTER_BIBLE
from app.contracts.storyboard import SCHEMA_VERSION, STANDARD_NEGATIVE_PROMPT
from app.engines.image_engine.prompt_builder import build_image_prompt
from app.engines.storyboard_engine.prompts import SYSTEM_PROMPT, build_user_prompt
from app.engines.storyboard_engine.validator import (
    validate_storyboard,
    build_coverage_matrix,
)
from app.engines.storyboard_engine.exceptions import (
    StoryboardEngineError,
    StoryboardValidationError,
)

logger = logging.getLogger("sia.engines.storyboard_engine")


class StoryboardEngine:
    """
    Transforms a Scenario into a Storyboard.

    Usage:
        from app.engines.storyboard_engine import StoryboardEngine
        engine = StoryboardEngine(llm_provider)
        storyboard = engine.process(scenario, knowledge_base)
    """

    def __init__(self, llm_provider: LLMProvider,
                 character_bible: dict = None):
        """
        Initialize the Storyboard Engine.

        Args:
            llm_provider: An LLMProvider instance (abstract).
            character_bible: Optional override. Defaults to project's CHARACTER_BIBLE.
        """
        self.llm = llm_provider
        self.character_bible = character_bible or CHARACTER_BIBLE

    def process(self, scenario: dict, knowledge_base: dict) -> dict:
        """
        Process a Scenario and produce a Storyboard.

        Args:
            scenario: The validated Scenario from the Story Engine.
            knowledge_base: The KnowledgeBase (for reference validation).

        Returns:
            A validated Storyboard dictionary.

        Raises:
            StoryboardEngineError: If input is invalid.
            StoryboardValidationError: If the output fails validation.
        """
        scenes = scenario.get("scenes", [])
        if not scenes:
            raise StoryboardEngineError("Scenario has no scenes.")

        logger.info(
            "Starting storyboard generation: %d scenes",
            len(scenes)
        )

        # 1. Build prompt
        user_prompt = build_user_prompt(scenario, knowledge_base, self.character_bible)

        # 2. Call LLM
        logger.info("Calling LLM for storyboard generation...")
        raw_result = self.llm.structured_generate(SYSTEM_PROMPT, user_prompt)

        # 3. Normalize
        logger.info("Building Storyboard from LLM response...")
        storyboard = self._normalize(raw_result, scenario, knowledge_base)

        # 4. Validate
        logger.info("Validating Storyboard...")
        errors = validate_storyboard(
            storyboard, scenario, knowledge_base, self.character_bible
        )

        if errors:
            critical = [
                e for e in errors
                if "not covered" in e.lower()
                or "does not exist" in e.lower()
                or "not in character bible" in e.lower()
                or "no pages" in e.lower()
                or "no panels" in e.lower()
                or "formula" in e.lower() and "image_prompt" in e.lower()
            ]

            if critical:
                logger.error("Storyboard validation: %d critical errors", len(critical))
                for err in critical:
                    logger.error("  - %s", err)
                raise StoryboardValidationError(
                    f"Storyboard validation failed: {len(critical)} critical error(s).",
                    errors=errors,
                )

            for err in errors:
                logger.warning("Validation warning: %s", err)

        # 5. Summary
        total_panels = sum(
            len(page.get("panels", []))
            for page in storyboard.get("pages", [])
        )
        logger.info(
            "Storyboard generated: %d pages, %d panels",
            len(storyboard["pages"]), total_panels
        )

        return storyboard

    def _normalize(self, raw: dict, scenario: dict,
                   knowledge_base: dict) -> dict:
        """Normalize LLM output into proper Storyboard structure."""
        pages = raw.get("pages", [])

        # Normalize panel IDs and ensure required fields
        panel_counter = 0
        for i, page in enumerate(pages):
            if "page_number" not in page:
                page["page_number"] = i + 1
            if "layout" not in page:
                page["layout"] = {"type": "grid", "columns": 2, "rows": 2, "custom": False}

            for j, panel in enumerate(page.get("panels", [])):
                panel_counter += 1

                # Ensure panel_id
                if not panel.get("id"):
                    panel["id"] = f"panel_{panel_counter:03d}"

                # Ensure source_scene_id
                if not panel.get("source_scene_id"):
                    # Try to infer from knowledge_refs
                    pass

                # Ensure panel_index
                if "panel_index" not in panel:
                    panel["panel_index"] = j

                # Ensure lists exist
                if "characters" not in panel:
                    panel["characters"] = []
                if "knowledge_refs" not in panel:
                    panel["knowledge_refs"] = []
                if "text_elements" not in panel:
                    panel["text_elements"] = []

                # Build image_prompt from visual_description if not present
                if "image_prompt" not in panel:
                    panel["image_prompt"] = self._build_image_prompt(panel)

                # Ensure negative_prompt
                if "negative_prompt" not in panel:
                    panel["negative_prompt"] = STANDARD_NEGATIVE_PROMPT

                # Ensure background
                if "background" not in panel:
                    panel["background"] = ""

                # Ensure shot_type and camera_angle
                if "shot_type" not in panel:
                    panel["shot_type"] = "medium"
                if "camera_angle" not in panel:
                    panel["camera_angle"] = "eye_level"

        # Build text_elements from scenario dialogues/narration
        self._attach_text_elements(pages, scenario, knowledge_base)

        # Build coverage matrix
        coverage_matrix = build_coverage_matrix({"pages": pages})

        storyboard = {
            "version": SCHEMA_VERSION,
            "source_scenario_title": scenario.get("title", ""),
            "pages": pages,
            "coverage_matrix": coverage_matrix,
        }

        return storyboard

    def _build_image_prompt(self, panel: dict) -> str:
        """
        Build an image prompt from panel visual data.

        F-10: delegates to the SINGLE canonical prompt builder in the image
        engine (which injects each character's canonical visual DNA — F-09),
        so there is exactly one source of truth for image prompts.
        """
        return build_image_prompt(panel, self.character_bible)

    def _compute_ke_narrative_roles(self, pages: list, ke_map: dict) -> dict:
        """
        Assign a narrative role to each occurrence of a formula/definition
        knowledge element across panels, to avoid verbatim repetition (F-08).

        For every ke, occurrences are ordered by (page, panel):
        - the FIRST occurrence  → "first_exposure"  (render full text)
        - the LAST occurrence    → "final_recap"     (render full text)
        - any MIDDLE occurrences → "reinforcement"   (render a short reference)

        A ke that appears only once is a single "first_exposure".

        Returns:
            {ke_id: {panel_id: role}}
        """
        # Collect ordered occurrences per ke (only formula/definition matter).
        occurrences: dict = {}
        for page in pages:
            for panel in page.get("panels", []):
                pid = panel.get("id", "")
                for ref in panel.get("knowledge_refs", []):
                    ke = ke_map.get(ref)
                    if ke and ke["type"] in ("formula", "definition"):
                        occurrences.setdefault(ref, []).append(pid)

        roles: dict = {}
        for ref, panel_ids in occurrences.items():
            roles[ref] = {}
            n = len(panel_ids)
            for i, pid in enumerate(panel_ids):
                if i == 0:
                    role = "first_exposure"
                elif i == n - 1:
                    role = "final_recap"
                else:
                    role = "reinforcement"
                roles[ref][pid] = role
        return roles

    def _attach_text_elements(self, pages: list, scenario: dict,
                              knowledge_base: dict):
        """
        Attach text_elements to panels based on source scene content.

        Dialogues, narration, formulas, and definitions are referenced
        so the Manga Composer can place them later.

        Anti-repetition (F-08): each formula/definition occurrence gets a
        narrative role. Only first_exposure and final_recap render the full
        text; reinforcement occurrences render a short reference so the same
        definition is not printed verbatim on every page.
        """
        # Build a map: scene_id → scene
        scene_map = {s["id"]: s for s in scenario.get("scenes", [])}

        # Build a map: knowledge_id → element
        ke_map = {e["id"]: e for e in knowledge_base.get("knowledge_elements", [])}

        # Narrative roles per (ke_id, panel_id) for anti-repetition (F-08).
        ke_roles = self._compute_ke_narrative_roles(pages, ke_map)

        for page in pages:
            for panel in page.get("panels", []):
                src_scene_id = panel.get("source_scene_id", "")
                scene = scene_map.get(src_scene_id, {})

                if not scene:
                    continue

                text_elements = panel.get("text_elements", [])

                # Add dialogues for characters in this panel
                panel_char_ids = {c.get("character_id") for c in panel.get("characters", [])}
                for dlg in scene.get("dialogues", []):
                    if dlg.get("character_id") in panel_char_ids:
                        text_elements.append({
                            "type": "dialogue",
                            "content": dlg["text"],
                            "character_id": dlg["character_id"],
                            "position_hint": "top_right",
                            "style": "speech_bubble",
                        })

                # Add narration if present
                narration = scene.get("narration", "")
                if narration and not any(t["type"] == "narration" for t in text_elements):
                    text_elements.append({
                        "type": "narration",
                        "content": narration,
                        "character_id": None,
                        "position_hint": "top_left",
                        "style": "narration_box",
                    })

                # Add formulas/definitions with an anti-repetition role (F-08).
                pid = panel.get("id", "")
                for ref in panel.get("knowledge_refs", []):
                    ke = ke_map.get(ref)
                    if not ke:
                        continue
                    role = ke_roles.get(ref, {}).get(pid, "first_exposure")
                    render_full = role in ("first_exposure", "final_recap")

                    if ke["type"] == "formula":
                        full_text = ke["content"]["expression_text"]
                        if render_full:
                            content = full_text
                        else:
                            # Reinforcement: reference the formula by its LHS
                            # (e.g. "F = …") without reprinting the full body.
                            lhs = full_text.split("=", 1)[0].strip()
                            content = f"{lhs} = …" if lhs else full_text
                        text_elements.append({
                            "type": "formula",
                            "content": content,
                            "character_id": None,
                            "position_hint": "center",
                            "style": "formula_overlay",
                            "source_knowledge_id": ref,
                            "rendering_mode": "overlay",
                            "narrative_role": role,
                            "render_full": render_full,
                        })
                    elif ke["type"] == "definition":
                        term = ke["content"].get("term", "")
                        full_def = ke["content"].get(
                            "definition_simplified",
                            ke["content"].get("definition_source", ""),
                        )
                        if render_full:
                            content = full_def
                        else:
                            # Reinforcement: recall only the term, not the body.
                            content = f"{term} (cf. définition)" if term else full_def
                        text_elements.append({
                            "type": "definition",
                            "content": content,
                            "character_id": None,
                            "position_hint": "bottom_center",
                            "style": "definition_box",
                            "source_knowledge_id": ref,
                            "narrative_role": role,
                            "render_full": render_full,
                        })

                panel["text_elements"] = text_elements

    def save(self, storyboard: dict, output_path: str):
        """Save the Storyboard to a JSON file."""
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(storyboard, f, ensure_ascii=False, indent=2)
        logger.info("Storyboard saved to: %s", output_path)
