"""
Stage Profiler — measures per-stage timing for the pipeline.

Records start/end/duration_ms/status per named stage.
Never logs or stores secrets.
"""

import time
import logging
from contextlib import contextmanager
from datetime import datetime

logger = logging.getLogger("sia.usage.profiler")


class StageProfiler:
    """
    Collects timing information for named pipeline stages.

    Usage:
        profiler = StageProfiler()
        with profiler.stage("knowledge_engine"):
            ...work...
        summary = profiler.summary()
    """

    def __init__(self):
        self._stages = {}   # name -> dict(start, end, duration_ms, status)
        self._order = []

    @contextmanager
    def stage(self, name: str):
        """Context manager timing a stage. Marks FAIL if an exception occurs."""
        start_iso = datetime.now().isoformat()
        start_perf = time.time()
        record = {
            "start_time": start_iso,
            "end_time": None,
            "duration_ms": 0,
            "status": "RUNNING",
        }
        if name not in self._stages:
            self._order.append(name)
        self._stages[name] = record

        try:
            yield record
            record["status"] = "PASS"
        except Exception:
            record["status"] = "FAIL"
            raise
        finally:
            record["end_time"] = datetime.now().isoformat()
            record["duration_ms"] = int((time.time() - start_perf) * 1000)
            logger.info("Stage '%s': %s in %d ms",
                        name, record["status"], record["duration_ms"])

    def get(self, name: str) -> dict:
        """Return the timing record for a stage (or empty dict)."""
        return self._stages.get(name, {})

    def summary(self) -> dict:
        """Return a per-stage timing summary in execution order."""
        total_ms = sum(s["duration_ms"] for s in self._stages.values())
        return {
            "total_duration_ms": total_ms,
            "stages": [
                {"stage": name, **self._stages[name]}
                for name in self._order
            ],
        }

    def format_summary(self) -> str:
        """Human-readable timing summary (no secrets)."""
        s = self.summary()
        lines = ["PIPELINE TIMING", "-" * 40]
        for st in s["stages"]:
            lines.append(
                f"  {st['stage']:<20} {st['status']:<7} {st['duration_ms']:>8} ms"
            )
        lines.append("-" * 40)
        lines.append(f"  {'TOTAL':<20} {'':<7} {s['total_duration_ms']:>8} ms")
        return "\n".join(lines)
