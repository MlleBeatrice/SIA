"""
SIA Usage Tracking — Provider-independent consumption tracking.

Records provider calls (LLM, image) per pipeline stage and produces a
run-level usage report. Cost and balance are only reported when the
provider actually supplies them; otherwise they are marked UNKNOWN.

NEVER logs or stores secrets.
"""

from app.usage.tracker import (
    UsageTracker,
    ProviderCallRecord,
    RunUsageReport,
    UNKNOWN,
)

__all__ = [
    "UsageTracker",
    "ProviderCallRecord",
    "RunUsageReport",
    "UNKNOWN",
]
