"""
Imọlẹ Image Provider — Image generation via Imọlẹ API.

Endpoint: POST /images/generations
Default model: imole-image
Cost: 5 cauris per generation

Documentation: https://imole.app/docs/models/imole-image

Available workflows:
    auto, standard, photoreal, identity_edit, outfit_transfer,
    strict_prompt, cinematic, retro_anime, watercolor, ink,
    dot_matrix, kids_drawing, neon_abstract, rainy_window,
    motion_blur, vintage_tarot, analog_vhs, aesthetic, isometric_3d
"""

import logging
import time
from pathlib import Path
from typing import Optional

from app.providers.image.base import ImageProvider
from app.providers.imole.client import ImoleClient
from app.providers.exceptions import ProviderResponseError

logger = logging.getLogger("sia.providers.imole.image")


# Mapping from generic orientation to Imọlẹ parameter
ORIENTATION_MAP = {
    "square": "square",
    "landscape": "landscape",
    "portrait": "portrait",
    "auto": "auto",
}


class ImoleImageProvider(ImageProvider):
    """
    Imọlẹ implementation of ImageProvider.

    Uses the Imọlẹ Image model for generation.
    Configuration:
    - IMOLE_API_KEY: API key (required)
    - IMOLE_IMAGE_MODEL: Model (optional, default: imole-image)

    Supported features:
    - Multiple workflows/styles (retro_anime, cinematic, etc.)
    - Seed for reproducibility
    - Reference images for identity/style transfer
    - Multiple resolutions (hd, fullhd, 2k)
    - Multiple orientations
    """

    DEFAULT_MODEL = "imole-image"

    # Workflows available for imole-image
    VALID_WORKFLOWS = [
        "auto", "standard", "photoreal", "identity_edit", "outfit_transfer",
        "strict_prompt", "cinematic", "retro_anime", "watercolor", "ink",
        "dot_matrix", "kids_drawing", "neon_abstract", "rainy_window",
        "motion_blur", "vintage_tarot", "analog_vhs", "aesthetic", "isometric_3d",
    ]

    def __init__(self, client: ImoleClient, model: str = None):
        """
        Initialize the Imọlẹ Image provider.

        Args:
            client: An ImoleClient instance.
            model: Model ID. Defaults to imole-image.
        """
        self._client = client
        self._model = model or self.DEFAULT_MODEL

    @property
    def model(self) -> str:
        """Currently configured image model."""
        return self._model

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
        Generate an image using Imọlẹ Image.

        Args:
            prompt: Visual description of the image.
            width: Desired width (used to determine orientation).
            height: Desired height (used to determine orientation).
            style: Workflow/style to use. Must be one of VALID_WORKFLOWS.
            seed: Optional seed for reproducibility.
            reference_images: Optional list of image URLs for reference.

        Returns:
            Dictionary with image data and metadata.
        """
        # Determine orientation from dimensions
        orientation = self._determine_orientation(width, height)

        # Determine resolution
        resolution = self._determine_resolution(width, height)

        # Map style to workflow
        workflow = style if style in self.VALID_WORKFLOWS else "auto"

        # Build payload
        payload = {
            "model": self._model,
            "prompt": prompt,
            "workflow": workflow,
            "resolution": resolution,
            "orientation": orientation,
            "output_format": "png",
            "n": 1,
        }

        # Add seed if provided
        if seed is not None:
            payload["seed"] = seed

        # Add reference images if provided (for identity_edit, style transfer)
        if reference_images:
            payload["images"] = [
                {"image_url": url} for url in reference_images
            ]

        logger.info(
            "Imọlẹ Image generate: model=%s, workflow=%s, resolution=%s, orientation=%s",
            self._model, workflow, resolution, orientation
        )
        start = time.time()

        response = self._client.post("/images/generations", payload)

        duration = time.time() - start
        logger.info("Imọlẹ Image response in %.2fs", duration)

        # Process the response
        return self._process_response(response, duration, seed)

    def _determine_orientation(self, width: int, height: int) -> str:
        """Determine orientation from width and height."""
        if width == height:
            return "square"
        elif width > height:
            return "landscape"
        else:
            return "portrait"

    def _determine_resolution(self, width: int, height: int) -> str:
        """Determine resolution tier from dimensions."""
        max_dim = max(width, height)
        if max_dim <= 1024:
            return "hd"
        elif max_dim <= 1920:
            return "fullhd"
        else:
            return "2k"

    def _process_response(self, response: dict, duration: float,
                          seed: int = None) -> dict:
        """
        Process the API response into a standardized format.

        The Imọlẹ Image API may return:
        - Direct image data (binary)
        - A JSON response with a job ID to poll
        - A JSON response with image URL
        """
        # If response contains raw binary data
        if response.get("_raw_content"):
            return {
                "image_url": None,
                "image_data": response.get("data"),
                "format": "png",
                "width": 0,
                "height": 0,
                "seed": seed,
                "provider": "imole",
                "model": self._model,
                "duration": duration,
            }

        # If response has data array (OpenAI-compatible format)
        data_list = response.get("data", [])
        if data_list and isinstance(data_list, list):
            first = data_list[0]
            image_url = first.get("url", "")
            return {
                "image_url": image_url,
                "image_data": None,
                "format": "png",
                "width": 0,
                "height": 0,
                "seed": seed,
                "provider": "imole",
                "model": self._model,
                "duration": duration,
            }

        # If response has a job ID (async generation)
        job_id = response.get("id") or response.get("job_id")
        if job_id:
            return self._poll_job(job_id, seed, duration)

        # Fallback: return what we have
        logger.warning("Unexpected Imọlẹ Image response format: %s", list(response.keys()))
        return {
            "image_url": None,
            "image_data": None,
            "format": "png",
            "width": 0,
            "height": 0,
            "seed": seed,
            "provider": "imole",
            "model": self._model,
            "duration": duration,
            "raw_response": response,
        }

    def _poll_job(self, job_id: str, seed: int, initial_duration: float,
                  max_wait: int = 120, interval: int = 3) -> dict:
        """
        Poll for an async image generation job to complete.

        Args:
            job_id: The job/image ID from the initial response.
            seed: The seed used for generation.
            initial_duration: Time already spent on the initial request.
            max_wait: Maximum seconds to wait for completion.
            interval: Seconds between polls.
        """
        logger.info("Polling Imọlẹ image job: %s", job_id)
        elapsed = 0

        while elapsed < max_wait:
            time.sleep(interval)
            elapsed += interval

            try:
                status_response = self._client.get(f"/images/jobs/{job_id}")
            except Exception as e:
                logger.warning("Poll error for job %s: %s", job_id, e)
                continue

            status = status_response.get("status", "")

            if status in ("completed", "succeeded", "ready"):
                # Try to download the image
                try:
                    image_data = self._client.get_raw(
                        f"/images/jobs/{job_id}/content"
                    )
                    return {
                        "image_url": None,
                        "image_data": image_data,
                        "format": "png",
                        "width": 0,
                        "height": 0,
                        "seed": seed,
                        "provider": "imole",
                        "model": self._model,
                        "duration": initial_duration + elapsed,
                        "job_id": job_id,
                    }
                except Exception as e:
                    # If download fails, return URL if available
                    url = status_response.get("url", "")
                    return {
                        "image_url": url,
                        "image_data": None,
                        "format": "png",
                        "width": 0,
                        "height": 0,
                        "seed": seed,
                        "provider": "imole",
                        "model": self._model,
                        "duration": initial_duration + elapsed,
                        "job_id": job_id,
                    }

            elif status in ("failed", "error"):
                error_msg = status_response.get("error", "Unknown error")
                raise ProviderResponseError(
                    f"Imọlẹ image generation failed: {error_msg}"
                )

            logger.info("Job %s status: %s (waited %ds)", job_id, status, elapsed)

        raise ProviderResponseError(
            f"Imọlẹ image generation timed out after {max_wait}s (job: {job_id})"
        )

    def save_image(self, result: dict, output_path: str) -> str:
        """
        Save a generated image to disk.

        Args:
            result: The result dictionary from generate_image().
            output_path: Path to save the image.

        Returns:
            The actual path where the file was saved.
        """
        import requests as req

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        if result.get("image_data"):
            # Save binary data directly
            with open(path, "wb") as f:
                f.write(result["image_data"])
        elif result.get("image_url"):
            # Download from URL (use certifi CA bundle for SSL)
            try:
                import certifi
                verify = certifi.where()
            except ImportError:
                verify = True
            resp = req.get(result["image_url"], timeout=60, verify=verify)
            resp.raise_for_status()
            with open(path, "wb") as f:
                f.write(resp.content)
        else:
            raise ProviderResponseError("No image data or URL to save.")

        logger.info("Image saved to: %s", path)
        return str(path)
