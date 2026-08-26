"""
Imọlẹ LLM Provider — Text generation via Imọlẹ API.

Uses the Chat Completions endpoint (OpenAI-compatible).
Endpoint: POST /chat/completions
Default model: gpt-5.6-luna (fast and economical)

Documentation: https://imole.app/docs/models/gpt-5.6-luna
"""

import json
import logging
import time

from app.providers.llm.base import LLMProvider
from app.providers.imole.client import ImoleClient
from app.providers.exceptions import ProviderResponseError

logger = logging.getLogger("sia.providers.imole.llm")


class ImoleLLMProvider(LLMProvider):
    """
    Imọlẹ implementation of LLMProvider.

    Uses the Chat Completions API (compatible with OpenAI format).
    Reads configuration from environment variables:
    - IMOLE_API_KEY: API key (required)
    - IMOLE_TEXT_MODEL: Model to use (optional, default: gpt-5.6-luna)
    """

    DEFAULT_MODEL = "gpt-5.6-luna"

    def __init__(self, client: ImoleClient, model: str = None):
        """
        Initialize the Imọlẹ LLM provider.

        Args:
            client: An ImoleClient instance (handles auth and HTTP).
            model: Model ID to use. Defaults to gpt-5.6-luna.
        """
        self._client = client
        self._model = model or self.DEFAULT_MODEL

    @property
    def model(self) -> str:
        """Currently configured model."""
        return self._model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a text response.

        Args:
            system_prompt: System instructions.
            user_prompt: User message.

        Returns:
            The text response from the model.
        """
        payload = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        }

        logger.info("Imọlẹ LLM generate: model=%s", self._model)
        start = time.time()

        response = self._client.post("/chat/completions", payload)

        duration = time.time() - start
        logger.info("Imọlẹ LLM response received in %.2fs", duration)

        # Extract the text from the Chat Completions response
        return self._extract_text(response)

    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        """
        Generate a structured JSON response.

        Adds response_format: json_object to instruct the model
        to return valid JSON.

        Args:
            system_prompt: System instructions (should request JSON output).
            user_prompt: User message.

        Returns:
            Parsed dictionary from the model's JSON response.

        Raises:
            ValueError: If the model's response is not valid JSON.
        """
        payload = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "response_format": {"type": "json_object"},
        }

        logger.info("Imọlẹ LLM structured_generate: model=%s", self._model)
        start = time.time()

        response = self._client.post("/chat/completions", payload)

        duration = time.time() - start
        logger.info("Imọlẹ LLM structured response in %.2fs", duration)

        # Extract text then parse as JSON
        text = self._extract_text(response)

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Imọlẹ returned invalid JSON: {e}\n"
                f"Raw response (first 500 chars): {text[:500]}"
            )

    def _extract_text(self, response: dict) -> str:
        """
        Extract the assistant's text from a Chat Completions response.

        Expected format:
        {
            "choices": [
                {"message": {"content": "..."}}
            ]
        }
        """
        try:
            choices = response.get("choices", [])
            if not choices:
                raise ProviderResponseError(
                    "Imọlẹ response has no choices."
                )
            content = choices[0].get("message", {}).get("content", "")
            if not content:
                raise ProviderResponseError(
                    "Imọlẹ response has empty content."
                )
            return content
        except (KeyError, IndexError, TypeError) as e:
            raise ProviderResponseError(
                f"Could not extract text from Imọlẹ response: {e}\n"
                f"Response keys: {list(response.keys()) if isinstance(response, dict) else 'not a dict'}"
            )
