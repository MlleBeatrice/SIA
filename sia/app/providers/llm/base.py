"""
LLM Provider — Abstract Base Class.

All LLM providers must implement this interface.
This ensures that engines never depend on a specific provider.
"""

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """
    Abstract interface for LLM providers.
    Engines use this interface — they never call a provider directly.
    """

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a text response from the LLM.

        Args:
            system_prompt: The system instructions.
            user_prompt: The user message/content to process.

        Returns:
            The LLM's text response.
        """
        pass

    @abstractmethod
    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        """
        Generate a structured JSON response from the LLM.

        Args:
            system_prompt: The system instructions (should ask for JSON output).
            user_prompt: The user message/content to process.

        Returns:
            A parsed dictionary from the LLM's JSON response.

        Raises:
            ValueError: If the LLM response is not valid JSON.
        """
        pass
