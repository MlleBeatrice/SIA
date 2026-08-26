"""
SIA Configuration — Loads environment variables.
"""

import os
from pathlib import Path


def load_env():
    """
    Load .env file into environment variables.
    Simple implementation without external dependencies.
    """
    env_path = Path(__file__).parent.parent.parent / ".env"
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip()
                    if key and key not in os.environ:
                        os.environ[key] = value


# --- LLM Provider ---

def get_llm_provider() -> str:
    """Get the configured LLM provider name."""
    return os.environ.get("LLM_PROVIDER", "openai")


def get_openai_api_key() -> str:
    """Get OpenAI API key from environment."""
    return os.environ.get("OPENAI_API_KEY", "")


def get_anthropic_api_key() -> str:
    """Get Anthropic API key from environment."""
    return os.environ.get("ANTHROPIC_API_KEY", "")


# --- Image Provider ---

def get_image_provider() -> str:
    """Get the configured Image provider name."""
    return os.environ.get("IMAGE_PROVIDER", "imole")


# --- Imọlẹ ---

def get_imole_api_key() -> str:
    """Get Imọlẹ API key from environment."""
    return os.environ.get("IMOLE_API_KEY", "")


def get_imole_base_url() -> str:
    """Get Imọlẹ API base URL (override for testing)."""
    return os.environ.get("IMOLE_BASE_URL", "https://api.imole.app/v1")


def get_imole_text_model() -> str:
    """Get the Imọlẹ text model to use."""
    return os.environ.get("IMOLE_TEXT_MODEL", "gpt-5.6-luna")


def get_imole_image_model() -> str:
    """Get the Imọlẹ image model to use."""
    return os.environ.get("IMOLE_IMAGE_MODEL", "imole-image")


# Load env on import
load_env()
