"""
LLM Provider Factory.

Creates the appropriate LLM provider based on configuration.
"""

from app.providers.llm.base import LLMProvider


def get_llm_provider(provider_name: str = None) -> LLMProvider:
    """
    Create and return the configured LLM provider.

    Args:
        provider_name: Name of the provider ("openai", "imole", "anthropic").
                      If None, reads from environment variable LLM_PROVIDER.

    Returns:
        An instance of LLMProvider.

    Raises:
        ValueError: If the provider is not supported or not configured.
    """
    from app.config import (
        get_llm_provider as get_provider_config,
        get_openai_api_key,
        get_imole_api_key,
        get_imole_base_url,
        get_imole_text_model,
    )

    if provider_name is None:
        provider_name = get_provider_config()

    provider_name = provider_name.lower().strip()

    if provider_name == "openai":
        from app.providers.llm.openai_provider import OpenAIProvider
        api_key = get_openai_api_key()
        return OpenAIProvider(api_key=api_key)

    elif provider_name == "imole":
        from app.providers.imole.client import ImoleClient
        from app.providers.imole.llm_provider import ImoleLLMProvider
        api_key = get_imole_api_key()
        base_url = get_imole_base_url()
        model = get_imole_text_model()
        client = ImoleClient(api_key=api_key, base_url=base_url)
        return ImoleLLMProvider(client=client, model=model)

    elif provider_name == "anthropic":
        raise ValueError(
            "Anthropic provider is not yet implemented. "
            "Use 'openai' or 'imole'."
        )

    else:
        raise ValueError(
            f"Unknown LLM provider: '{provider_name}'. "
            f"Supported providers: openai, imole, anthropic"
        )
