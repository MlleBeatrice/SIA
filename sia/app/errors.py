"""
User-facing error mapping (F-14).

Translates internal exceptions/pipeline failures into friendly, secret-free
messages for the UI. Never exposes stack traces, provider internals, or any
part of an API key.
"""

import re

# Patterns that must never appear in a user-facing message.
_SECRET_PATTERNS = [
    re.compile(r"imole_live_[A-Za-z0-9_]+"),
    re.compile(r"(?i)api[_-]?key\s*[:=]\s*\S+"),
    re.compile(r"Bearer\s+\S+"),
]

# Friendly guidance per stage.
_STAGE_HINTS = {
    "PDF Processor": "The PDF could not be read. Make sure it is a valid, text-based PDF.",
    "Knowledge Engine": "We couldn't extract knowledge from this document. Try a clearer or more structured PDF.",
    "Story Engine": "We couldn't build a narrative from this content.",
    "Storyboard Engine": "We couldn't lay out the story into panels.",
    "Image Engine": "Image generation failed. This can be temporary — please retry.",
    "Manga Composer": "We couldn't assemble the final pages.",
    "Final Validation": "The generated manga didn't pass final quality checks.",
}


def sanitize(message: str) -> str:
    """Remove anything that looks like a secret from a message."""
    if not message:
        return ""
    clean = str(message)
    for pat in _SECRET_PATTERNS:
        clean = pat.sub("[redacted]", clean)
    return clean


def to_user_message(report: dict = None, exception: Exception = None) -> dict:
    """
    Build a user-facing error payload.

    Args:
        report: a pipeline report dict (may contain report["error"]).
        exception: an exception raised outside the pipeline report flow.

    Returns:
        {
          "stage": str,            # where it failed (best effort)
          "message": str,          # friendly, secret-free message
          "retryable": bool,       # whether a simple retry may help
        }
    """
    stage = "?"
    raw = ""

    if report and isinstance(report.get("error"), dict):
        stage = report["error"].get("step", "?")
        raw = report["error"].get("message", "")
    elif exception is not None:
        raw = str(exception)

    raw = sanitize(raw)

    # Retryable if it's an image/transient issue.
    retryable = stage == "Image Engine" or any(
        kw in raw.lower() for kw in ("rate limit", "timeout", "temporarily", "connection")
    )

    hint = _STAGE_HINTS.get(stage, "Something went wrong while generating the manga.")
    message = hint
    if retryable:
        message += " You can retry."

    return {"stage": stage, "message": message, "retryable": retryable}
