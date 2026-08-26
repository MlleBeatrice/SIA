"""
Image Engine — Mock Image Provider.

A deterministic mock that generates synthetic image assets for testing.
No network calls, no API keys, no cost.
"""

import hashlib
import struct
import logging
from pathlib import Path

from app.providers.image.base import ImageProvider

logger = logging.getLogger("sia.engines.image_engine.mock")


class MockImageProvider(ImageProvider):
    """
    Deterministic mock image provider for testing.

    Generates a minimal valid PNG file (1x1 pixel) so that:
    - File exists on disk
    - MIME type is correct
    - No network call is made
    - Tests are reproducible
    """

    def generate_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        style: str = "auto",
        seed: int = None,
        reference_images: list = None,
    ) -> dict:
        """Generate a mock image asset (minimal PNG bytes)."""
        # Deterministic seed from prompt
        if seed is None:
            seed = int(hashlib.md5(prompt.encode()).hexdigest()[:8], 16)

        logger.info("MockImageProvider: generating (seed=%d, style=%s)", seed, style)

        return {
            "image_url": None,
            "image_data": _create_minimal_png(),
            "format": "png",
            "width": width,
            "height": height,
            "seed": seed,
            "provider": "mock",
            "model": "mock-v1",
            "duration": 0.01,
        }


def _create_minimal_png() -> bytes:
    """
    Create a minimal valid 1x1 white PNG file.
    This is a real PNG that image tools can open.
    """
    # PNG signature
    signature = b'\x89PNG\r\n\x1a\n'

    # IHDR chunk (width=1, height=1, bit_depth=8, color_type=2 (RGB))
    ihdr_data = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
    ihdr = _make_chunk(b'IHDR', ihdr_data)

    # IDAT chunk (compressed pixel data for 1x1 RGB white pixel)
    import zlib
    raw_data = b'\x00\xff\xff\xff'  # filter byte + RGB white
    compressed = zlib.compress(raw_data)
    idat = _make_chunk(b'IDAT', compressed)

    # IEND chunk
    iend = _make_chunk(b'IEND', b'')

    return signature + ihdr + idat + iend


def _make_chunk(chunk_type: bytes, data: bytes) -> bytes:
    """Create a PNG chunk with CRC."""
    import zlib
    length = struct.pack('>I', len(data))
    crc = struct.pack('>I', zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    return length + chunk_type + data + crc
