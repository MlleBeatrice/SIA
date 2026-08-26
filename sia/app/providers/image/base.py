"""
Image Provider — Abstract Base Class.

All image providers must implement this interface.
This ensures that the Image Engine never depends on a specific provider.
"""

from abc import ABC, abstractmethod


class ImageProvider(ABC):
    """
    Abstract interface for image generation providers.
    The Image Engine uses this interface — it never calls a provider directly.
    """

    @abstractmethod
    def generate_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        style: str = "auto",
        seed: int = None,
        reference_images: list = None,
    ) -> dict:
        """
        Generate an image from a text prompt.

        Args:
            prompt: Visual description of the image to generate.
            width: Desired width in pixels (approximate, provider may adjust).
            height: Desired height in pixels (approximate, provider may adjust).
            style: Style preset (provider-specific).
            seed: Optional seed for reproducibility (if supported).
            reference_images: Optional list of reference image URLs/paths.

        Returns:
            A dictionary with at minimum:
            {
                "image_url": "string or None",
                "image_data": "bytes or None",
                "format": "png|jpeg|webp",
                "width": int,
                "height": int,
                "seed": int or None,
                "provider": "string",
                "model": "string"
            }

        Raises:
            ProviderConfigurationError: If not properly configured.
            ProviderAuthenticationError: If API key is invalid.
            ProviderRequestError: If the request is malformed.
            ProviderResponseError: If the response cannot be processed.
        """
        pass
