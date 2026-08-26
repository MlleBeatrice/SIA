"""
Image Engine — Local file cache (F-02, F-03, F-13).

A simple, robust on-disk cache keyed by the full generation fingerprint.
On a cache hit, the previously generated PNG is reused instead of calling
the (slow, paid) image provider again. This also enables cheap "resume":
re-running the pipeline reuses every valid asset already produced.

Design rules:
- The cache key is the full fingerprint (prompt + negative + provider +
  model + dimensions + style). See compute_prompt_fingerprint (F-03).
- Every cache file is validated on read (F-02 robustness): the PNG must
  exist, be non-empty and openable, and the metadata must be valid JSON.
- Corrupt or partial entries are treated as a miss (never a crash).
- No secrets are ever written to the cache (prompts only, never keys).
"""

import json
import logging
import shutil
from pathlib import Path

logger = logging.getLogger("sia.engines.image_engine.cache")


class ImageCache:
    """
    File-based image cache.

    Layout:
        <cache_dir>/<fingerprint>.png    → the image bytes
        <cache_dir>/<fingerprint>.json   → metadata (provider, model, dims...)
    """

    def __init__(self, cache_dir: str, enabled: bool = True):
        self.enabled = enabled
        self.cache_dir = Path(cache_dir)
        if self.enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        # Best-effort stats for observability (F-11).
        self.hits = 0
        self.misses = 0

    def _paths(self, fingerprint: str):
        png = self.cache_dir / f"{fingerprint}.png"
        meta = self.cache_dir / f"{fingerprint}.json"
        return png, meta

    def get(self, fingerprint: str) -> dict | None:
        """
        Return cached metadata (including the on-disk image path) for a
        fingerprint, or None on miss / invalid entry.
        """
        if not self.enabled or not fingerprint:
            self.misses += 1
            return None

        png, meta = self._paths(fingerprint)

        if not png.exists() or not meta.exists():
            self.misses += 1
            return None

        # Validate the PNG is non-empty and openable (F-02 robustness).
        try:
            if png.stat().st_size == 0:
                raise ValueError("empty cached image")
            from PIL import Image as _PILImage
            with _PILImage.open(png) as _im:
                _im.verify()
        except Exception as e:
            logger.warning("Corrupt cached image for %s (%s) — treating as miss",
                           fingerprint, e)
            self._discard(fingerprint)
            self.misses += 1
            return None

        # Validate metadata JSON.
        try:
            with open(meta, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            logger.warning("Corrupt cache metadata for %s (%s) — treating as miss",
                           fingerprint, e)
            self._discard(fingerprint)
            self.misses += 1
            return None

        data["file_path"] = str(png)
        self.hits += 1
        logger.info("Image cache HIT for %s", fingerprint)
        return data

    def put(self, fingerprint: str, image_path: str, metadata: dict) -> str | None:
        """
        Store an image (copied from image_path) and its metadata under the
        fingerprint. Returns the cached PNG path, or None if disabled/failed.
        """
        if not self.enabled or not fingerprint:
            return None

        src = Path(image_path)
        if not src.exists() or src.stat().st_size == 0:
            logger.warning("Refusing to cache missing/empty image: %s", image_path)
            return None

        png, meta = self._paths(fingerprint)
        try:
            # Write atomically-ish: copy to temp then replace.
            tmp_png = png.with_suffix(".png.tmp")
            shutil.copyfile(src, tmp_png)
            tmp_png.replace(png)

            safe_meta = {k: v for k, v in metadata.items() if k != "image_data"}
            tmp_meta = meta.with_suffix(".json.tmp")
            with open(tmp_meta, "w", encoding="utf-8") as f:
                json.dump(safe_meta, f, ensure_ascii=False, indent=2)
            tmp_meta.replace(meta)
        except Exception as e:
            logger.warning("Failed to write cache for %s: %s", fingerprint, e)
            return None

        logger.info("Image cached for %s", fingerprint)
        return str(png)

    def _discard(self, fingerprint: str):
        """Remove a (corrupt) cache entry, ignoring errors."""
        png, meta = self._paths(fingerprint)
        for p in (png, meta):
            try:
                if p.exists():
                    p.unlink()
            except Exception:
                pass
