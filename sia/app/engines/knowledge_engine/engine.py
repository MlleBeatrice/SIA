"""
Knowledge Engine — Main engine.

Transforms a DocumentStructure into a KnowledgeBase.
This is the pedagogical heart of SIA.

Pipeline position:
    PDF Processor → DocumentStructure → [Knowledge Engine] → KnowledgeBase

Responsibilities:
- Extract concepts, definitions, formulas, examples from a document
- Preserve provenance (page, position, original_text)
- Classify importance (critical/high/medium/low)
- Identify relationships between knowledge elements
- Validate output integrity (especially formulas)
- Never invent information absent from the source

Does NOT:
- Generate scenarios or storyboards
- Decide how knowledge should be presented visually
- Depend on any specific LLM provider
"""

import json
import logging
from datetime import datetime

from app.providers.llm.base import LLMProvider
from app.engines.knowledge_engine.prompts import SYSTEM_PROMPT, build_user_prompt
from app.engines.knowledge_engine.validator import validate_knowledge_base
from app.engines.knowledge_engine.exceptions import (
    KnowledgeEngineError,
    KnowledgeValidationError,
    FormulaValidationError,
)

logger = logging.getLogger("sia.engines.knowledge_engine")


class KnowledgeEngine:
    """
    The Knowledge Engine extracts structured pedagogical knowledge
    from a DocumentStructure using an LLM provider.

    Usage:
        from app.providers.llm import get_llm_provider
        from app.engines.knowledge_engine import KnowledgeEngine

        llm = get_llm_provider()
        engine = KnowledgeEngine(llm)
        knowledge_base = engine.process(document_structure)
    """

    def __init__(self, llm_provider: LLMProvider):
        """
        Initialize the Knowledge Engine.

        Args:
            llm_provider: An LLMProvider instance (abstract — any provider works).
        """
        self.llm = llm_provider

    def process(self, document_structure: dict) -> dict:
        """
        Process a DocumentStructure and produce a KnowledgeBase.

        Args:
            document_structure: The output of the PDF Processor.

        Returns:
            A validated KnowledgeBase dictionary.

        Raises:
            KnowledgeValidationError: If the LLM output fails critical validation.
            FormulaValidationError: If a formula was modified from source.
            ValueError: If the LLM returns invalid JSON.
        """
        content_blocks = document_structure.get("content", [])
        logger.info(
            "Starting knowledge extraction: %d content blocks",
            len(content_blocks)
        )

        # 1. Build the prompt from the document
        user_prompt = build_user_prompt(document_structure)

        # 2. Call the LLM via the abstract provider
        logger.info("Calling LLM for knowledge extraction...")
        raw_result = self.llm.structured_generate(SYSTEM_PROMPT, user_prompt)

        # 3. Normalize the result into a full KnowledgeBase
        logger.info("Building KnowledgeBase from LLM response...")
        knowledge_base = self._build_knowledge_base(raw_result, document_structure)

        # 4. Enrich provenance from DocumentStructure
        self._enrich_provenance(knowledge_base, document_structure)

        # 5. Validate formulas against source
        self._validate_formulas_against_source(knowledge_base, document_structure)

        # 6. Validate the full result
        logger.info("Validating KnowledgeBase...")
        errors = validate_knowledge_base(knowledge_base)

        if errors:
            critical_errors = [
                e for e in errors
                if "Missing 'id'" in e
                or "Missing 'content'" in e
                or "No knowledge elements" in e
                or "Duplicate ID" in e
            ]

            if critical_errors:
                logger.error(
                    "Critical validation errors (%d): %s",
                    len(critical_errors), critical_errors
                )
                raise KnowledgeValidationError(
                    f"Knowledge Engine validation failed with {len(critical_errors)} critical error(s).",
                    errors=errors,
                )

            # Non-critical warnings
            for err in errors:
                logger.warning("Validation warning: %s", err)

        # 7. Summary
        elements = knowledge_base["knowledge_elements"]
        relationships = knowledge_base["relationships"]
        logger.info(
            "Knowledge extraction complete: %d elements, %d relationships",
            len(elements), len(relationships)
        )
        self._log_coverage(knowledge_base)

        return knowledge_base

    def _build_knowledge_base(self, llm_result: dict,
                              document_structure: dict) -> dict:
        """
        Build a complete KnowledgeBase from the LLM result.

        Adds metadata and educational_profile from the DocumentStructure.
        """
        source_file = document_structure.get("metadata", {}).get("source_file", "unknown")
        educational_profile = document_structure.get("educational_profile", {})

        # Extract title from LLM result or document
        title = llm_result.get("title", "")
        if not title:
            for block in document_structure.get("content", []):
                if block.get("type") == "heading" and block.get("level", 0) == 1:
                    title = block.get("text", "")
                    break
            if not title:
                title = source_file

        knowledge_base = {
            "metadata": {
                "source_file": source_file,
                "title": title,
                "extraction_date": datetime.now().isoformat()
            },
            "educational_profile": educational_profile,
            "knowledge_elements": llm_result.get("knowledge_elements", []),
            "relationships": llm_result.get("relationships", [])
        }

        # Ensure IDs are properly formatted (ke_001, ke_002, ...)
        self._normalize_ids(knowledge_base)

        return knowledge_base

    def _normalize_ids(self, knowledge_base: dict):
        """
        Ensure all IDs follow the ke_XXX format and are unique.
        If the LLM generated non-standard IDs, renumber them.
        """
        elements = knowledge_base.get("knowledge_elements", [])
        relationships = knowledge_base.get("relationships", [])

        id_map = {}
        needs_renumber = False

        for i, element in enumerate(elements):
            old_id = element.get("id", "")
            if not old_id or not old_id.startswith("ke_"):
                needs_renumber = True
            id_map[old_id] = f"ke_{i + 1:03d}"

        if needs_renumber:
            for i, element in enumerate(elements):
                old_id = element.get("id", f"unknown_{i}")
                new_id = f"ke_{i + 1:03d}"
                id_map[old_id] = new_id
                element["id"] = new_id

            for rel in relationships:
                old_from = rel.get("from", "")
                old_to = rel.get("to", "")
                if old_from in id_map:
                    rel["from"] = id_map[old_from]
                if old_to in id_map:
                    rel["to"] = id_map[old_to]

    def _enrich_provenance(self, knowledge_base: dict,
                           document_structure: dict):
        """
        Enrich provenance with position data from DocumentStructure.

        If the LLM returned a provenance with page and original_text but
        no position, try to find the matching block in DocumentStructure
        and copy its position.
        """
        content_blocks = document_structure.get("content", [])

        for element in knowledge_base.get("knowledge_elements", []):
            provenance = element.get("provenance", {})
            if not provenance:
                continue

            # If position is empty or missing, try to find it from source
            position = provenance.get("position", {})
            if not position or position == {}:
                page = provenance.get("page")
                original_text = provenance.get("original_text", "")

                if page and original_text:
                    # Find matching block in DocumentStructure
                    matched_block = self._find_matching_block(
                        content_blocks, page, original_text
                    )
                    if matched_block:
                        provenance["position"] = matched_block.get(
                            "position", {}
                        )

    def _find_matching_block(self, content_blocks: list, page: int,
                             original_text: str) -> dict:
        """
        Find a content block in DocumentStructure that matches
        the given page and text.
        """
        if not original_text:
            return None

        # Normalize text for comparison
        search_text = original_text.strip().lower()

        for block in content_blocks:
            if block.get("page") != page:
                continue
            block_text = block.get("text", "").strip().lower()
            # Exact match or contained
            if block_text == search_text or search_text in block_text or block_text in search_text:
                return block

        return None

    def _validate_formulas_against_source(self, knowledge_base: dict,
                                          document_structure: dict):
        """
        Validate that formulas in KnowledgeBase match the source document.

        Checks that expression_text is consistent with original_text
        and with formula blocks in DocumentStructure.

        Raises:
            FormulaValidationError: If a formula was clearly modified.
        """
        content_blocks = document_structure.get("content", [])
        # Collect all formula texts from the source
        source_formulas = set()
        for block in content_blocks:
            if block.get("type") == "formula":
                source_formulas.add(block.get("text", "").strip())

        for element in knowledge_base.get("knowledge_elements", []):
            if element.get("type") != "formula":
                continue

            content = element.get("content", {})
            provenance = element.get("provenance", {})

            expression_text = content.get("expression_text", "").strip()
            original_text = provenance.get("original_text", "").strip()

            if not expression_text or not original_text:
                continue

            # Check: expression_text should be contained in or equal to original_text
            # (original_text might be a longer passage containing the formula)
            expr_normalized = expression_text.lower().replace(" ", "")
            orig_normalized = original_text.lower().replace(" ", "")

            if expr_normalized not in orig_normalized and orig_normalized not in expr_normalized:
                # Check against source formula blocks
                found_in_source = False
                for src_formula in source_formulas:
                    src_normalized = src_formula.lower().replace(" ", "")
                    if expr_normalized in src_normalized or src_normalized in expr_normalized:
                        found_in_source = True
                        break

                if not found_in_source:
                    logger.warning(
                        "Formula %s may have been modified: expression_text='%s' vs original_text='%s'",
                        element.get("id"), expression_text, original_text
                    )
                    raise FormulaValidationError(
                        formula_id=element.get("id", "unknown"),
                        expected=original_text,
                        actual=expression_text,
                    )

    def _log_coverage(self, knowledge_base: dict):
        """Log a coverage summary."""
        elements = knowledge_base.get("knowledge_elements", [])

        concepts = [e for e in elements if e["type"] == "concept"]
        definitions = [e for e in elements if e["type"] == "definition"]
        formulas = [e for e in elements if e["type"] == "formula"]
        examples = [e for e in elements if e["type"] == "example"]

        critical = [e for e in elements if e.get("importance") == "critical"]
        high = [e for e in elements if e.get("importance") == "high"]
        no_provenance = [e for e in elements if not e.get("provenance", {}).get("original_text")]

        logger.info("Coverage: %d concepts, %d definitions, %d formulas, %d examples",
                    len(concepts), len(definitions), len(formulas), len(examples))
        logger.info("Importance: %d critical, %d high", len(critical), len(high))

        if no_provenance:
            logger.warning("%d element(s) without original_text in provenance",
                          len(no_provenance))

    def get_coverage_report(self, knowledge_base: dict) -> dict:
        """
        Produce a structured coverage report.

        Args:
            knowledge_base: The KnowledgeBase to analyze.

        Returns:
            A dictionary with coverage metrics.
        """
        elements = knowledge_base.get("knowledge_elements", [])
        relationships = knowledge_base.get("relationships", [])

        concepts = [e for e in elements if e["type"] == "concept"]
        definitions = [e for e in elements if e["type"] == "definition"]
        formulas = [e for e in elements if e["type"] == "formula"]
        examples = [e for e in elements if e["type"] == "example"]

        critical = [e for e in elements if e.get("importance") == "critical"]
        high = [e for e in elements if e.get("importance") == "high"]
        medium = [e for e in elements if e.get("importance") == "medium"]
        low = [e for e in elements if e.get("importance") == "low"]
        no_provenance = [e for e in elements if not e.get("provenance", {}).get("original_text")]

        return {
            "total_elements": len(elements),
            "concepts": len(concepts),
            "definitions": len(definitions),
            "formulas": len(formulas),
            "examples": len(examples),
            "relationships": len(relationships),
            "importance": {
                "critical": len(critical),
                "high": len(high),
                "medium": len(medium),
                "low": len(low),
            },
            "elements_without_provenance": len(no_provenance),
        }

    def save(self, knowledge_base: dict, output_path: str):
        """
        Save the KnowledgeBase to a JSON file.

        Args:
            knowledge_base: The KnowledgeBase to save.
            output_path: Path to the output JSON file.
        """
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(knowledge_base, f, ensure_ascii=False, indent=2)
        logger.info("KnowledgeBase saved to: %s", output_path)
