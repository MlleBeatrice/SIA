"""
Data Contract: ImageAsset

Represents a generated image asset linked to a storyboard panel.
Traceable: KnowledgeElement → Scene → Panel → ImageAsset
"""

VALID_IMAGE_FORMATS = ["png", "jpeg", "webp"]
VALID_MIME_TYPES = ["image/png", "image/jpeg", "image/webp"]
VALID_STATUSES = ["pending", "generating", "completed", "failed"]
