"""
Knowledge Engine — The pedagogical heart of SIA.

Transforms a DocumentStructure into a structured KnowledgeBase.
"""

from app.engines.knowledge_engine.engine import KnowledgeEngine
from app.engines.knowledge_engine.exceptions import (
    KnowledgeEngineError,
    KnowledgeValidationError,
    FormulaValidationError,
)

__all__ = [
    "KnowledgeEngine",
    "KnowledgeEngineError",
    "KnowledgeValidationError",
    "FormulaValidationError",
]
