"""
Image Provider Factory.

Creates the appropriate Image provider based on configuration.
"""

from app.providers.image.base import ImageProvider


def get_image_provider(provider_name: str = None) -> ImageProvider:
    """
    Create and return the configured Image provider.

    Args:
        provider_name: Name of the provider ("imole", "openai").
                      If None, reads from IMAGE_PROVIDER env variable.

    Returns:
        An instance of ImageProvider.

    Raises:
        ValueError: If the provider is not supported or not configured.
    """
    from app.config import (
        get_image_provider as get_provider_config,
        get_imole_api_key,
        get_imole_base_url,
        get_imole_image_model,
    )

    if provider_name is None:
        provider_name = get_provider_config()

    provider_name = provider_name.lower().strip()

    if provider_name == "imole":
        from app.providers.imole.client import ImoleClient
        from app.providers.imole.image_provider import ImoleImageProvider
        api_key = get_imole_api_key()
        base_url = get_imole_base_url()
        model = get_imole_image_model()
        client = ImoleClient(api_key=api_key, base_url=base_url)
        return ImoleImageProvider(client=client, model=model)

    elif provider_name == "openai":
        raise ValueError(
            "OpenAI image provider is not yet implemented. "
            "Use 'imole'."
        )

    else:
        raise ValueError(
            f"Unknown Image provider: '{provider_name}'. "
            f"Supported providers: imole"
        )
