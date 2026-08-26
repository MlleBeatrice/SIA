"""
Image Engine — Main engine.

Generates visual assets from storyboard panels using an ImageProvider.
Produces illustrations WITHOUT text, formulas, or dialogue.

Pipeline position:
    Storyboard Engine → Storyboard → [Image Engine] → ImageAssets
"""

import json
import logging
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from app.providers.image.base import ImageProvider
from app.providers.exceptions import (
    ProviderError,
    ProviderRateLimitError,
    ProviderAuthenticationError,
    ProviderQuotaError,
)
from app.characters import CHARACTER_BIBLE
from app.engines.image_engine.prompt_builder import (
    build_image_prompt,
    build_negative_prompt,
    compute_prompt_fingerprint,
    select_panel_seed,
    DEFAULT_STYLE,
)
from app.engines.image_engine.validator import (
    validate_panel_for_generation,
    validate_image_asset,
)
from app.engines.image_engine.exceptions import (
    ImageEngineError,
    ImageValidationError,
    ImageGenerationError,
)
from app.engines.image_engine.cache import ImageCache

logger = logging.getLogger("sia.engines.image_engine")

# Errors that should NOT be retried
NON_RETRYABLE_ERRORS = (
    ProviderAuthenticationError,
    ProviderQuotaError,
    ImageValidationError,
)

# Default configuration
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
MAX_RETRIES = 2
RETRY_DELAY = 2  # seconds

# F-01: bounded concurrency for image generation (I/O-bound → threads).
DEFAULT_MAX_CONCURRENT_IMAGE_REQUESTS = 3


class ImageEngine:
    """
    Generates visual assets from storyboard panels.

    Usage:
        from app.engines.image_engine import ImageEngine
        from app.engines.image_engine.mock_provider import MockImageProvider

        engine = ImageEngine(MockImageProvider())
        assets = engine.process_storyboard(storyboard, knowledge_base)
    """

    def __init__(self, image_provider: ImageProvider,
                 character_bible: dict = None,
                 style: dict = None,
                 output_dir: str = None,
                 width: int = DEFAULT_WIDTH,
                 height: int = DEFAULT_HEIGHT,
                 max_retries: int = MAX_RETRIES,
                 max_concurrent: int = DEFAULT_MAX_CONCURRENT_IMAGE_REQUESTS,
                 cache_enabled: bool = True,
                 cache_dir: str = None):
        """
        Initialize the Image Engine.

        Args:
            image_provider: An ImageProvider instance (abstract).
            character_bible: Override Character Bible.
            style: Style profile override.
            output_dir: Directory to save generated images.
            width: Default image width.
            height: Default image height.
            max_retries: Max retries on retryable errors.
            max_concurrent: Max images generated in parallel (F-01).
            cache_enabled: Reuse cached images by fingerprint (F-02/F-13).
            cache_dir: Cache directory. Defaults to a shared 'cache' folder
                       so cache survives across runs (enables resume).
        """
        self.provider = image_provider
        self.character_bible = character_bible or CHARACTER_BIBLE
        self.style = style or DEFAULT_STYLE
        self.output_dir = Path(output_dir or "data/output/illustrations")
        self.width = width
        self.height = height
        self.max_retries = max_retries
        self.max_concurrent = max(1, int(max_concurrent))

        # F-02/F-13: shared cache (default lives outside the per-run dir so
        # that a re-run reuses previously generated images = resume).
        default_cache = Path("data/output/cache/images")
        self.cache = ImageCache(
            cache_dir=str(cache_dir or default_cache),
            enabled=cache_enabled,
        )

    def process_storyboard(self, storyboard: dict,
                           knowledge_base: dict) -> list:
        """
        Process all panels in a storyboard and generate images.

        Args:
            storyboard: The validated Storyboard.
            knowledge_base: The KnowledgeBase (for validation).

        Returns:
            List of ImageAsset dictionaries.

        Raises:
            ImageEngineError: If critical errors occur.
        """
        panels = []
        for page in storyboard.get("pages", []):
            for panel in page.get("panels", []):
                panels.append(panel)

        if not panels:
            raise ImageEngineError("Storyboard has no panels.")

        logger.info(
            "Image Engine: processing %d panels (max_concurrent=%d, cache=%s)",
            len(panels), self.max_concurrent, "on" if self.cache.enabled else "off",
        )

        # F-01: bounded-concurrency generation. Each panel is independent
        # (its own prompt, cache key, and output file) so there is no shared
        # mutable state between workers. Output order is preserved by mapping
        # each future back to its original index.
        if self.max_concurrent <= 1 or len(panels) == 1:
            assets = [self.generate_panel_image(p, knowledge_base) for p in panels]
        else:
            assets = [None] * len(panels)
            first_error = None
            with ThreadPoolExecutor(max_workers=self.max_concurrent) as pool:
                future_to_index = {
                    pool.submit(self.generate_panel_image, panel, knowledge_base): i
                    for i, panel in enumerate(panels)
                }
                for future in as_completed(future_to_index):
                    idx = future_to_index[future]
                    try:
                        assets[idx] = future.result()
                    except Exception as e:  # capture first failure, keep others
                        logger.error("Panel %d generation failed: %s", idx, e)
                        if first_error is None:
                            first_error = e
            if first_error is not None:
                # Surface the first failure once all in-flight work has settled.
                raise first_error

        logger.info("Image Engine: %d assets generated", len(assets))
        return assets

    def generate_panel_image(self, panel: dict,
                             knowledge_base: dict) -> dict:
        """
        Generate an image for a single panel.

        Args:
            panel: A storyboard panel.
            knowledge_base: For validation.

        Returns:
            An ImageAsset dictionary.

        Raises:
            ImageValidationError: If the panel is invalid.
            ImageGenerationError: If generation fails after retries.
        """
        panel_id = panel.get("id", "unknown")

        # 1. Validate panel
        errors = validate_panel_for_generation(panel, knowledge_base, self.character_bible)
        if errors:
            raise ImageValidationError(
                f"Panel '{panel_id}' validation failed.",
                panel_id=panel_id,
                errors=errors,
            )

        # 2. Build prompt
        prompt = panel.get("image_prompt") or build_image_prompt(
            panel, self.character_bible, self.style
        )
        negative = panel.get("negative_prompt") or build_negative_prompt(panel, self.style)

        # 3. Stable per-character seed for consistent rendering (F-09).
        seed = select_panel_seed(panel, self.character_bible)

        # 4. Compute the full fingerprint (F-03): cache key includes the
        # resolved prompts, provider, model, dimensions and stable seed.
        provider_name = getattr(self.provider, "name", type(self.provider).__name__)
        provider_model = getattr(self.provider, "model", "unknown")
        fingerprint = compute_prompt_fingerprint(
            panel, self.style,
            prompt=f"{prompt}|seed={seed}",
            negative_prompt=negative,
            provider=provider_name,
            model=provider_model,
            width=self.width,
            height=self.height,
        )

        self.output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.output_dir / f"{panel_id}.png"

        # 5. Cache lookup (F-02/F-13). On hit, copy the cached PNG into this
        # run's output dir and build the asset without calling the provider.
        cached = self.cache.get(fingerprint)
        if cached is not None:
            try:
                import shutil as _shutil
                _shutil.copyfile(cached["file_path"], file_path)
                logger.info("Reusing cached image for panel '%s' (%s)",
                            panel_id, fingerprint)
                return self._build_asset(
                    panel_id=panel_id,
                    prompt=prompt,
                    negative=negative,
                    fingerprint=fingerprint,
                    file_path=file_path,
                    saved=True,
                    result={
                        "provider": cached.get("provider", provider_name),
                        "model": cached.get("model", provider_model),
                        "format": cached.get("format", "png"),
                        "width": cached.get("width", 0),
                        "height": cached.get("height", 0),
                        "seed": cached.get("seed"),
                        "image_url": cached.get("image_url"),
                        "duration": 0,
                    },
                    cache_hit=True,
                )
            except Exception as e:
                logger.warning("Cache copy failed for '%s' (%s) — regenerating",
                               panel_id, e)

        # 6. Generate with retry (cache miss)
        logger.info("Generating image for panel '%s'...", panel_id)
        result = self._generate_with_retry(prompt, negative, panel_id, seed=seed)

        # 7. Save to disk (download URL if needed)
        saved = False

        if result.get("image_data"):
            with open(file_path, "wb") as f:
                f.write(result["image_data"])
            saved = True
        elif result.get("image_url"):
            # Provider returned a URL — download it via the provider's save helper
            try:
                if hasattr(self.provider, "save_image"):
                    self.provider.save_image(result, str(file_path))
                    saved = True
            except Exception as e:
                logger.warning("Could not download image for '%s': %s", panel_id, e)

        # 8. Store in cache for reuse/resume (F-02/F-13), then build asset.
        if saved:
            self.cache.put(fingerprint, str(file_path), {
                "provider": result.get("provider", "unknown"),
                "model": result.get("model", "unknown"),
                "format": result.get("format", "png"),
                "width": result.get("width", 0),
                "height": result.get("height", 0),
                "seed": result.get("seed"),
                "image_url": result.get("image_url"),
            })

        return self._build_asset(
            panel_id=panel_id,
            prompt=prompt,
            negative=negative,
            fingerprint=fingerprint,
            file_path=file_path,
            saved=saved,
            result=result,
            cache_hit=False,
        )

    def _build_asset(self, *, panel_id: str, prompt: str, negative: str,
                     fingerprint: str, file_path: Path, saved: bool,
                     result: dict, cache_hit: bool) -> dict:
        """Assemble a validated ImageAsset from a generation/cache result."""
        # Read actual dimensions from the saved file (providers may not report them)
        actual_width = result.get("width", 0) or 0
        actual_height = result.get("height", 0) or 0
        if saved and (actual_width <= 0 or actual_height <= 0):
            try:
                from PIL import Image as _PILImage
                with _PILImage.open(file_path) as _im:
                    actual_width, actual_height = _im.size
            except Exception as e:
                logger.warning("Could not read dimensions for '%s': %s", panel_id, e)
        if actual_width <= 0:
            actual_width = self.width
        if actual_height <= 0:
            actual_height = self.height

        asset = {
            "asset_id": f"img_{panel_id}_{fingerprint[:8]}",
            "panel_id": panel_id,
            "provider": result.get("provider", "unknown"),
            "model": result.get("model", "unknown"),
            "prompt": prompt,
            "negative_prompt": negative,
            "width": actual_width,
            "height": actual_height,
            "format": result.get("format", "png"),
            "mime_type": f"image/{result.get('format', 'png')}",
            "file_path": str(file_path) if saved else None,
            "image_url": result.get("image_url"),
            "seed": result.get("seed"),
            "fingerprint": fingerprint,
            "cache_hit": cache_hit,
            "status": "completed",
            "created_at": datetime.now().isoformat(),
            "generation_metadata": {
                "duration": result.get("duration", 0),
                "style": self.style.get("name", ""),
                "cache_hit": cache_hit,
            },
        }

        # Validate asset
        asset_errors = validate_image_asset(asset)
        if asset_errors:
            logger.warning("Asset validation warnings for '%s': %s", panel_id, asset_errors)

        logger.info("Image %s for panel '%s': %s",
                    "reused" if cache_hit else "generated", panel_id, asset["asset_id"])
        return asset

    def _generate_with_retry(self, prompt: str, negative: str,
                             panel_id: str, seed: int = None) -> dict:
        """
        Call the image provider with retry logic.

        Non-retryable errors (auth, quota) are raised immediately.
        Retryable errors are retried up to max_retries times.

        Args:
            seed: Optional stable per-character seed (F-09) for consistent
                  rendering. Passed to the provider when supported.
        """
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                result = self.provider.generate_image(
                    prompt=prompt,
                    width=self.width,
                    height=self.height,
                    style=self.style.get("name", "auto"),
                    seed=seed,
                )
                return result

            except NON_RETRYABLE_ERRORS as e:
                # Never retry these
                raise ImageGenerationError(
                    f"Panel '{panel_id}': non-retryable error: {e}",
                    panel_id=panel_id,
                    retries=attempt - 1,
                ) from e

            except ProviderRateLimitError as e:
                wait = e.retry_after or RETRY_DELAY * attempt
                logger.warning(
                    "Rate limited on panel '%s' (attempt %d/%d), waiting %ds",
                    panel_id, attempt, self.max_retries, wait
                )
                if attempt < self.max_retries:
                    time.sleep(wait)
                last_error = e

            except ProviderError as e:
                logger.warning(
                    "Provider error on panel '%s' (attempt %d/%d): %s",
                    panel_id, attempt, self.max_retries, e
                )
                if attempt < self.max_retries:
                    time.sleep(RETRY_DELAY)
                last_error = e

            except Exception as e:
                logger.error("Unexpected error on panel '%s': %s", panel_id, e)
                last_error = e
                break

        raise ImageGenerationError(
            f"Panel '{panel_id}': generation failed after {self.max_retries} attempts: {last_error}",
            panel_id=panel_id,
            retries=self.max_retries,
        )

    def save_manifest(self, assets: list, output_path: str):
        """Save a manifest of all generated assets."""
        manifest = {
            "generated_at": datetime.now().isoformat(),
            "total_assets": len(assets),
            "style": self.style.get("name", ""),
            "assets": assets,
        }
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        logger.info("Manifest saved: %s", output_path)
