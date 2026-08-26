"""
Story Engine — Main engine.

Transforms a KnowledgeBase + Character Bible into a narrative Scenario.

Pipeline position:
    Knowledge Engine → KnowledgeBase → [Story Engine] → Scenario
"""

import json
import logging
from datetime import datetime

from app.providers.llm.base import LLMProvider
from app.characters import CHARACTER_BIBLE
from app.engines.story_engine.prompts import SYSTEM_PROMPT, build_user_prompt
from app.engines.story_engine.validator import (
    validate_scenario,
    build_coverage_matrix,
)
from app.engines.story_engine.exceptions import (
    StoryEngineError,
    ScenarioValidationError,
    CoverageError,
)

logger = logging.getLogger("sia.engines.story_engine")


class StoryEngine:
    """
    Transforms a KnowledgeBase into a narrative Scenario using an LLM.

    Usage:
        from app.providers.llm import get_llm_provider
        from app.engines.story_engine import StoryEngine

        llm = get_llm_provider()
        engine = StoryEngine(llm)
        scenario = engine.process(knowledge_base)
    """

    def __init__(self, llm_provider: LLMProvider,
                 character_bible: dict = None):
        """
        Initialize the Story Engine.

        Args:
            llm_provider: An LLMProvider instance (abstract).
            character_bible: Optional override for Character Bible.
                           Defaults to the project's CHARACTER_BIBLE.
        """
        self.llm = llm_provider
        self.character_bible = character_bible or CHARACTER_BIBLE

    def process(self, knowledge_base: dict) -> dict:
        """
        Process a KnowledgeBase and produce a Scenario.

        Args:
            knowledge_base: The output of the Knowledge Engine.

        Returns:
            A validated Scenario dictionary.

        Raises:
            ScenarioValidationError: If the Scenario fails validation.
            CoverageError: If critical elements are not covered.
            ValueError: If the LLM returns invalid JSON.
        """
        elements = knowledge_base.get("knowledge_elements", [])
        if not elements:
            raise StoryEngineError("KnowledgeBase has no knowledge_elements.")

        critical_high = [e for e in elements if e["importance"] in ("critical", "high")]
        logger.info(
            "Starting story generation: %d elements (%d critical/high)",
            len(elements), len(critical_high)
        )
        logger.info(
            "Characters available: %d",
            len(self.character_bible)
        )

        # 1. Build prompt
        user_prompt = build_user_prompt(knowledge_base, self.character_bible)

        # 2. Call LLM
        logger.info("Calling LLM for scenario generation...")
        raw_result = self.llm.structured_generate(SYSTEM_PROMPT, user_prompt)

        # 3. Normalize
        logger.info("Building Scenario from LLM response...")
        scenario = self._normalize_scenario(raw_result)

        # 4. Compute coverage matrix from actual knowledge_refs (not LLM-declared)
        scenario["coverage_matrix"] = build_coverage_matrix(scenario)

        # 5. Validate
        logger.info("Validating Scenario...")
        errors = validate_scenario(scenario, knowledge_base, self.character_bible)

        if errors:
            critical_errors = [
                e for e in errors
                if "not covered" in e.lower()
                or "does not exist" in e.lower()
                or "not in character bible" in e.lower()
                or "no scenes" in e.lower()
            ]

            if critical_errors:
                logger.error("Scenario validation failed: %d critical errors", len(critical_errors))
                for err in critical_errors:
                    logger.error("  - %s", err)
                raise ScenarioValidationError(
                    f"Scenario validation failed with {len(critical_errors)} critical error(s).",
                    errors=errors,
                )

            # Non-critical warnings
            for err in errors:
                logger.warning("Validation warning: %s", err)

        # 6. Summary
        logger.info(
            "Scenario generated: %d scenes, %d characters, %d knowledge refs covered",
            len(scenario.get("scenes", [])),
            len(scenario.get("characters_used", [])),
            len(scenario.get("coverage_matrix", {})),
        )

        return scenario

    def _normalize_scenario(self, raw: dict) -> dict:
        """Normalize the LLM output into a proper Scenario structure."""
        scenario = {
            "title": raw.get("title", ""),
            "characters_used": raw.get("characters_used", []),
            "scenes": raw.get("scenes", []),
            "coverage_matrix": {},  # Will be computed from actual refs
        }

        # Normalize scene IDs
        for i, scene in enumerate(scenario["scenes"]):
            if not scene.get("id"):
                scene["id"] = f"scene_{i + 1:03d}"
            # Ensure knowledge_refs exists
            if "knowledge_refs" not in scene:
                scene["knowledge_refs"] = []
            # Ensure dialogues exists
            if "dialogues" not in scene:
                scene["dialogues"] = []
            # Ensure narration exists
            if "narration" not in scene:
                scene["narration"] = ""
            # Ensure presentation_forms exists
            if "presentation_forms" not in scene:
                scene["presentation_forms"] = {}
            # Preserve the narrative beat if provided (F-07); default neutral.
            if "narrative_beat" not in scene:
                scene["narrative_beat"] = ""

        return scenario

    def save(self, scenario: dict, output_path: str):
        """Save the Scenario to a JSON file."""
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(scenario, f, ensure_ascii=False, indent=2)
        logger.info("Scenario saved to: %s", output_path)
