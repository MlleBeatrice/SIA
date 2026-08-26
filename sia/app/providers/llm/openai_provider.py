"""
OpenAI LLM Provider — Concrete implementation.

Uses the OpenAI API (GPT-4 or similar) to generate responses.
"""

import json
from app.providers.llm.base import LLMProvider


class OpenAIProvider(LLMProvider):
    """
    OpenAI implementation of LLMProvider.
    Requires OPENAI_API_KEY in environment variables.
    """

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        """
        Initialize the OpenAI provider.

        Args:
            api_key: OpenAI API key.
            model: Model to use (default: gpt-4o-mini for cost efficiency).
        """
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required. Set it in your .env file.")

        self.api_key = api_key
        self.model = model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate a text response using OpenAI."""
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2  # Low temperature for factual/structured output
        )

        return response.choices[0].message.content

    def structured_generate(self, system_prompt: str, user_prompt: str) -> dict:
        """
        Generate a structured JSON response using OpenAI.

        The system prompt should instruct the model to respond in JSON.
        """
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        raw_text = response.choices[0].message.content

        try:
            return json.loads(raw_text)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"LLM returned invalid JSON: {e}\n"
                f"Raw response (first 500 chars): {raw_text[:500]}"
            )
