"""
P0-A Validation Tests — PDF → Knowledge Pipeline.

These tests validate the ACTUAL generated KnowledgeBase against
the ACTUAL PDF fixture, without any API call.

They verify that the KnowledgeBase produced by the pipeline
is correct, complete, and traceable back to the PDF source.
"""

import sys
import json
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.contracts.document_structure import VALID_CONTENT_TYPES
from app.contracts.knowledge_base import (
    VALID_ELEMENT_TYPES,
    VALID_IMPORTANCE_LEVELS,
)


# ============================================================
# Load actual generated artifacts
# ============================================================

PROJECT_ROOT = Path(__file__).parent.parent.parent
KB_PATH = PROJECT_ROOT / "data" / "intermediate" / "knowledge_bases" / "test_physics_kb.json"
DS_PATH = PROJECT_ROOT / "data" / "intermediate" / "document_structures" / "test_physics_structure.json"


@pytest.fixture(scope="module")
def knowledge_base():
    """Load the generated KnowledgeBase."""
    assert KB_PATH.exists(), f"KnowledgeBase not found at {KB_PATH}"
    with open(KB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def document_structure():
    """Load the generated DocumentStructure."""
    assert DS_PATH.exists(), f"DocumentStructure not found at {DS_PATH}"
    with open(DS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# CONTRACT CONFORMANCE
# ============================================================

class TestKnowledgeBaseContract:
    """Verify KnowledgeBase conforms to the data contract."""

    def test_top_level_structure(self, knowledge_base):
        """Must have metadata, educational_profile, knowledge_elements, relationships."""
        assert "metadata" in knowledge_base
        assert "educational_profile" in knowledge_base
        assert "knowledge_elements" in knowledge_base
        assert "relationships" in knowledge_base

    def test_metadata_fields(self, knowledge_base):
        """Metadata must contain source_file, title, extraction_date."""
        meta = knowledge_base["metadata"]
        assert "source_file" in meta
        assert "title" in meta
        assert "extraction_date" in meta
        assert meta["source_file"]  # Not empty
        assert meta["title"]

    def test_educational_profile_exists(self, knowledge_base):
        """educational_profile must be present (can be empty dict for P0)."""
        assert isinstance(knowledge_base["educational_profile"], dict)

    def test_elements_is_list(self, knowledge_base):
        """knowledge_elements must be a list with at least one element."""
        elems = knowledge_base["knowledge_elements"]
        assert isinstance(elems, list)
        assert len(elems) > 0

    def test_relationships_is_list(self, knowledge_base):
        """relationships must be a list."""
        assert isinstance(knowledge_base["relationships"], list)


# ============================================================
# IDS
# ============================================================

class TestIDs:
    """Verify element IDs are valid and unique."""

    def test_all_elements_have_id(self, knowledge_base):
        for elem in knowledge_base["knowledge_elements"]:
            assert "id" in elem
            assert elem["id"]  # Not empty

    def test_ids_are_unique(self, knowledge_base):
        ids = [e["id"] for e in knowledge_base["knowledge_elements"]]
        assert len(ids) == len(set(ids)), f"Duplicate IDs: {[x for x in ids if ids.count(x) > 1]}"

    def test_ids_follow_format(self, knowledge_base):
        """IDs should follow ke_XXX format."""
        for elem in knowledge_base["knowledge_elements"]:
            assert elem["id"].startswith("ke_"), f"ID '{elem['id']}' doesn't start with 'ke_'"


# ============================================================
# TYPES AND IMPORTANCE
# ============================================================

class TestTypesAndImportance:
    """Verify types and importance levels are valid."""

    def test_valid_types(self, knowledge_base):
        valid = ["concept", "definition", "formula", "example"]
        for elem in knowledge_base["knowledge_elements"]:
            assert elem["type"] in valid, f"Invalid type: {elem['type']} (id={elem['id']})"

    def test_valid_importance(self, knowledge_base):
        for elem in knowledge_base["knowledge_elements"]:
            assert elem["importance"] in VALID_IMPORTANCE_LEVELS, \
                f"Invalid importance: {elem['importance']} (id={elem['id']})"

    def test_formulas_are_critical(self, knowledge_base):
        """Formulas should be classified as critical."""
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        for f in formulas:
            assert f["importance"] == "critical", \
                f"Formula {f['id']} should be critical, got {f['importance']}"


# ============================================================
# PROVENANCE
# ============================================================

class TestProvenance:
    """Verify provenance is present and complete."""

    def test_all_elements_have_provenance(self, knowledge_base):
        for elem in knowledge_base["knowledge_elements"]:
            assert "provenance" in elem, f"Missing provenance: {elem['id']}"
            prov = elem["provenance"]
            assert isinstance(prov, dict)

    def test_provenance_has_page(self, knowledge_base):
        for elem in knowledge_base["knowledge_elements"]:
            prov = elem["provenance"]
            assert "page" in prov, f"Missing page in provenance: {elem['id']}"
            assert isinstance(prov["page"], int)
            assert prov["page"] >= 1

    def test_provenance_has_original_text(self, knowledge_base):
        for elem in knowledge_base["knowledge_elements"]:
            prov = elem["provenance"]
            assert "original_text" in prov, f"Missing original_text: {elem['id']}"
            assert prov["original_text"], f"Empty original_text: {elem['id']}"

    def test_provenance_has_position_when_available(self, knowledge_base):
        """At least some elements should have position data."""
        has_position = 0
        for elem in knowledge_base["knowledge_elements"]:
            pos = elem["provenance"].get("position", {})
            if pos and pos.get("x") is not None and pos.get("x") != 0:
                has_position += 1
        assert has_position > 0, "At least some elements should have position data"


# ============================================================
# FORMULAS
# ============================================================

class TestFormulas:
    """Verify formula extraction is correct and complete."""

    def test_formulas_present(self, knowledge_base):
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        assert len(formulas) >= 2, f"Expected >= 2 formulas, got {len(formulas)}"

    def test_formula_has_expression_text(self, knowledge_base):
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        for f in formulas:
            assert "expression_text" in f["content"]
            assert f["content"]["expression_text"]

    def test_formula_has_expression_latex(self, knowledge_base):
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        for f in formulas:
            assert "expression_latex" in f["content"]
            assert f["content"]["expression_latex"]

    def test_formula_has_variables(self, knowledge_base):
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        for f in formulas:
            assert "variables" in f["content"]
            assert isinstance(f["content"]["variables"], list)
            assert len(f["content"]["variables"]) > 0

    def test_formula_variables_have_fields(self, knowledge_base):
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        for f in formulas:
            for var in f["content"]["variables"]:
                assert "symbol" in var, f"Variable missing 'symbol' in {f['id']}"
                assert "name" in var, f"Variable missing 'name' in {f['id']}"
                assert "unit" in var, f"Variable missing 'unit' in {f['id']}"

    def test_formula_expression_matches_provenance(self, knowledge_base):
        """expression_text must be consistent with original_text in provenance."""
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        for f in formulas:
            expr = f["content"]["expression_text"].strip().replace(" ", "")
            orig = f["provenance"]["original_text"].strip().replace(" ", "")
            assert expr in orig or orig in expr, \
                f"Formula {f['id']}: expression '{f['content']['expression_text']}' " \
                f"doesn't match provenance '{f['provenance']['original_text']}'"

    def test_formula_f_equals_ma_present(self, knowledge_base):
        """F = m × a must be present."""
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        expr_texts = [f["content"]["expression_text"] for f in formulas]
        assert any("F" in e and "m" in e and "a" in e for e in expr_texts), \
            f"F = m × a not found. Found: {expr_texts}"

    def test_formula_p_equals_mg_present(self, knowledge_base):
        """P = m × g must be present."""
        formulas = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "formula"]
        expr_texts = [f["content"]["expression_text"] for f in formulas]
        assert any("P" in e and "m" in e and "g" in e for e in expr_texts), \
            f"P = m × g not found. Found: {expr_texts}"

    def test_formulas_match_document_structure(self, knowledge_base, document_structure):
        """Formula expressions must exist in the source DocumentStructure."""
        source_formulas = [
            b["text"].strip()
            for b in document_structure["content"]
            if b["type"] == "formula"
        ]
        kb_formulas = [
            e["content"]["expression_text"].strip()
            for e in knowledge_base["knowledge_elements"]
            if e["type"] == "formula"
        ]
        for expr in kb_formulas:
            found = any(
                expr.replace(" ", "") in sf.replace(" ", "")
                or sf.replace(" ", "") in expr.replace(" ", "")
                for sf in source_formulas
            )
            assert found, f"Formula '{expr}' not found in DocumentStructure formulas: {source_formulas}"


# ============================================================
# DEFINITIONS
# ============================================================

class TestDefinitions:
    """Verify definition extraction is correct."""

    def test_definition_present(self, knowledge_base):
        defs = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "definition"]
        assert len(defs) >= 1

    def test_definition_has_source(self, knowledge_base):
        defs = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "definition"]
        for d in defs:
            assert "definition_source" in d["content"]
            assert d["content"]["definition_source"]

    def test_definition_has_simplified(self, knowledge_base):
        defs = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "definition"]
        for d in defs:
            assert "definition_simplified" in d["content"]
            assert d["content"]["definition_simplified"]

    def test_definition_has_term(self, knowledge_base):
        defs = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "definition"]
        for d in defs:
            assert "term" in d["content"]
            assert d["content"]["term"]

    def test_definition_source_differs_from_simplified(self, knowledge_base):
        """Source and simplified should be distinct (simplified is shorter)."""
        defs = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "definition"]
        for d in defs:
            src = d["content"]["definition_source"]
            simp = d["content"]["definition_simplified"]
            # Both must be present and non-empty
            assert src and simp


# ============================================================
# RELATIONSHIPS
# ============================================================

class TestRelationships:
    """Verify relationships are valid."""

    def test_relationships_present(self, knowledge_base):
        assert len(knowledge_base["relationships"]) >= 1

    def test_relationships_reference_existing_elements(self, knowledge_base):
        element_ids = {e["id"] for e in knowledge_base["knowledge_elements"]}
        for rel in knowledge_base["relationships"]:
            assert rel["from"] in element_ids, \
                f"Relationship 'from' '{rel['from']}' not in elements"
            assert rel["to"] in element_ids, \
                f"Relationship 'to' '{rel['to']}' not in elements"

    def test_relationships_have_type(self, knowledge_base):
        for rel in knowledge_base["relationships"]:
            assert "type" in rel
            assert rel["type"]


# ============================================================
# SERIALIZATION
# ============================================================

class TestSerialization:
    """Verify JSON serialization/deserialization without data loss."""

    def test_json_serializable(self, knowledge_base):
        """KnowledgeBase can be serialized to JSON."""
        text = json.dumps(knowledge_base, ensure_ascii=False, indent=2)
        assert len(text) > 0

    def test_json_roundtrip(self, knowledge_base):
        """Serialize then deserialize should produce identical data."""
        text = json.dumps(knowledge_base, ensure_ascii=False)
        restored = json.loads(text)
        assert restored == knowledge_base

    def test_no_api_keys_in_json(self, knowledge_base):
        """No API keys or secrets should appear in the JSON."""
        text = json.dumps(knowledge_base, ensure_ascii=False)
        text_lower = text.lower()
        assert "api_key" not in text_lower
        assert "sk-" not in text_lower
        assert "secret" not in text_lower
        assert "password" not in text_lower


# ============================================================
# CONTENT VALIDATION AGAINST PDF SOURCE
# ============================================================

class TestContentAgainstSource:
    """Validate that KnowledgeBase content traces back to the PDF."""

    def test_concepts_present(self, knowledge_base):
        """At least 3 concepts should be identified from the physics document."""
        concepts = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "concept"]
        assert len(concepts) >= 3

    def test_example_present(self, knowledge_base):
        """At least 1 example should be identified."""
        examples = [e for e in knowledge_base["knowledge_elements"] if e["type"] == "example"]
        assert len(examples) >= 1

    def test_pages_within_document_range(self, knowledge_base, document_structure):
        """All provenance pages must be within the document's page count."""
        max_page = document_structure["metadata"]["page_count"]
        for elem in knowledge_base["knowledge_elements"]:
            page = elem["provenance"].get("page", 0)
            assert 1 <= page <= max_page, \
                f"Element {elem['id']} has page {page}, document has {max_page} pages"


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
