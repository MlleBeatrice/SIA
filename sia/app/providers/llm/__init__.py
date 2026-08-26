"""
LLM Provider Abstraction.

The Knowledge Engine and other engines call LLMProvider methods.
They never call OpenAI/Anthropic directly.
"""

from app.providers.llm.base import LLMProvider
from app.providers.llm.openai_provider import OpenAIProvider
from app.providers.llm.factory import get_llm_provider

__all__ = ["LLMProvider", "OpenAIProvider", "get_llm_provider"]
