"""
SIA Configuration — Loads environment variables.
"""

import os
from pathlib import Path


def load_env():
    """
    Load configuration into environment variables.

    Sources, in order of precedence (existing os.environ always wins):
    1. A local .env file (developer machine).
    2. Streamlit secrets (st.secrets) when running on Streamlit Cloud, where
       there is no .env file. Secrets are configured in the app settings UI.

    This keeps local development and cloud deployment working with the same
    code, and never requires committing a real key to the repository.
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

    _load_streamlit_secrets()


def _load_streamlit_secrets():
    """
    Best-effort load of Streamlit secrets into os.environ.

    Silently does nothing if Streamlit is not installed or no secrets are
    configured (e.g. plain CLI usage). Existing environment values take
    precedence, so a local .env is never overridden.
    """
    try:
        import streamlit as st
    except Exception:
        return

    try:
        secrets = st.secrets
    except Exception:
        # Accessing st.secrets with no secrets file raises; ignore quietly.
        return

    try:
        for key, value in secrets.items():
            if isinstance(value, (str, int, float)) and key not in os.environ:
                os.environ[key] = str(value)
    except Exception:
        return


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
