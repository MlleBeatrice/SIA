"""
Usage Tracker — records provider calls and builds a run usage report.

Design principles:
- Provider-independent (works with Imọlẹ, mock, future providers).
- "Best effort but exact": only report cost/balance when actually available.
- Unknown values are explicitly marked UNKNOWN, never estimated.
- Never stores or logs secrets.
"""

import time
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional

# Sentinel for values the provider did not supply.
UNKNOWN = "UNKNOWN"


@dataclass
class ProviderCallRecord:
    """
    A single provider call (one LLM completion or one image generation).

    Cost/tokens are Optional: None means the provider did not report them.
    """
    stage: str                        # e.g. "knowledge_engine", "image_engine"
    provider: str                     # e.g. "imole", "mock"
    model: str                        # e.g. "gpt-5.6-luna", "imole-image"
    operation: str                    # "llm" | "image"
    success: bool = True
    duration_ms: int = 0
    retries: int = 0
    cache_hit: bool = False
    # Only set when the provider actually reports them:
    cost_cauris: Optional[float] = None
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    error: Optional[str] = None       # short reason, never a secret

    def to_dict(self) -> dict:
        d = asdict(self)
        # Represent missing cost/tokens explicitly as UNKNOWN for reports
        for key in ("cost_cauris", "input_tokens", "output_tokens", "total_tokens"):
            if d[key] is None:
                d[key] = UNKNOWN
        return d


@dataclass
class StageUsage:
    """Aggregated usage for one pipeline stage."""
    stage: str
    provider: Optional[str] = None
    model: Optional[str] = None
    calls: int = 0
    successes: int = 0
    errors: int = 0
    retries: int = 0
    duration_ms: int = 0
    cost_cauris_known: float = 0.0
    calls_with_unknown_cost: int = 0

    def to_dict(self) -> dict:
        d = asdict(self)
        # If no call reported a cost, present total cost as UNKNOWN
        if self.calls > 0 and self.calls_with_unknown_cost == self.calls:
            d["cost_cauris"] = UNKNOWN
        else:
            d["cost_cauris"] = round(self.cost_cauris_known, 4)
        return d


@dataclass
class RunUsageReport:
    """Full usage report for a pipeline run."""
    run_id: str
    started_at: str
    ended_at: Optional[str] = None
    duration_ms: int = 0
    records: list = field(default_factory=list)
    stages: dict = field(default_factory=dict)
    balance_before: Optional[float] = None
    balance_after: Optional[float] = None

    def to_dict(self) -> dict:
        # Totals
        llm_calls = sum(1 for r in self.records if r.operation == "llm")
        image_calls = sum(1 for r in self.records if r.operation == "image")
        cache_hits = sum(1 for r in self.records if r.cache_hit)
        cache_misses = sum(1 for r in self.records if not r.cache_hit and r.operation == "image")
        retries = sum(r.retries for r in self.records)
        errors = sum(1 for r in self.records if not r.success)

        known_costs = [r.cost_cauris for r in self.records if r.cost_cauris is not None]
        unknown_cost_calls = sum(1 for r in self.records if r.cost_cauris is None)
        total_known_cost = round(sum(known_costs), 4) if known_costs else 0.0

        return {
            "run_id": self.run_id,
            "started_at": self.started_at,
            "ended_at": self.ended_at or UNKNOWN,
            "duration_ms": self.duration_ms,
            "totals": {
                "llm_calls": llm_calls,
                "image_generations": image_calls,
                "errors": errors,
                "retries": retries,
                "cache_hits": cache_hits,
                "cache_misses": cache_misses,
            },
            "cost": {
                "known_cauris": total_known_cost if known_costs else UNKNOWN,
                "calls_with_unknown_cost": unknown_cost_calls,
            },
            "balance": {
                "before": self.balance_before if self.balance_before is not None else UNKNOWN,
                "after": self.balance_after if self.balance_after is not None else UNKNOWN,
            },
            "stages": {name: su.to_dict() for name, su in self.stages.items()},
            "calls": [r.to_dict() for r in self.records],
        }


class UsageTracker:
    """
    Collects ProviderCallRecords during a run and produces a RunUsageReport.

    Usage:
        tracker = UsageTracker()
        with tracker.stage("image_engine") as stage_ctx:
            rec = tracker.record_call(
                stage="image_engine", provider="imole", model="imole-image",
                operation="image", success=True, duration_ms=1200,
                cost_cauris=None,  # None → UNKNOWN
            )
        report = tracker.build_report()
    """

    def __init__(self):
        self.run_id = f"run_{uuid.uuid4().hex[:12]}"
        self.started_at = datetime.now().isoformat()
        self._start_perf = time.time()
        self.records: list = []
        self.balance_before: Optional[float] = None
        self.balance_after: Optional[float] = None

    def set_balance_before(self, value: Optional[float]):
        """Set the balance before the run (None → UNKNOWN)."""
        self.balance_before = value

    def set_balance_after(self, value: Optional[float]):
        """Set the balance after the run (None → UNKNOWN)."""
        self.balance_after = value

    def record_call(self, stage: str, provider: str, model: str,
                    operation: str, success: bool = True,
                    duration_ms: int = 0, retries: int = 0,
                    cache_hit: bool = False,
                    cost_cauris: Optional[float] = None,
                    input_tokens: Optional[int] = None,
                    output_tokens: Optional[int] = None,
                    total_tokens: Optional[int] = None,
                    error: Optional[str] = None) -> ProviderCallRecord:
        """Record a single provider call. Returns the created record."""
        record = ProviderCallRecord(
            stage=stage, provider=provider, model=model, operation=operation,
            success=success, duration_ms=duration_ms, retries=retries,
            cache_hit=cache_hit, cost_cauris=cost_cauris,
            input_tokens=input_tokens, output_tokens=output_tokens,
            total_tokens=total_tokens, error=error,
        )
        self.records.append(record)
        return record

    def _aggregate_stages(self) -> dict:
        stages: dict = {}
        for r in self.records:
            su = stages.get(r.stage)
            if su is None:
                su = StageUsage(stage=r.stage, provider=r.provider, model=r.model)
                stages[r.stage] = su
            su.calls += 1
            su.successes += 1 if r.success else 0
            su.errors += 0 if r.success else 1
            su.retries += r.retries
            su.duration_ms += r.duration_ms
            if r.cost_cauris is not None:
                su.cost_cauris_known += r.cost_cauris
            else:
                su.calls_with_unknown_cost += 1
        return stages

    def build_report(self) -> RunUsageReport:
        """Finalize and return the run usage report."""
        report = RunUsageReport(
            run_id=self.run_id,
            started_at=self.started_at,
            ended_at=datetime.now().isoformat(),
            duration_ms=int((time.time() - self._start_perf) * 1000),
            records=list(self.records),
            stages=self._aggregate_stages(),
            balance_before=self.balance_before,
            balance_after=self.balance_after,
        )
        return report

    def format_report(self, report: RunUsageReport = None) -> str:
        """
        Produce a human-readable, secret-free usage report string.
        """
        if report is None:
            report = self.build_report()
        d = report.to_dict()
        t = d["totals"]
        cost = d["cost"]
        bal = d["balance"]

        lines = []
        lines.append("=" * 50)
        lines.append("SIA — IMOLẸ USAGE REPORT")
        lines.append("=" * 50)
        lines.append(f"Run ID:   {d['run_id']}")
        lines.append(f"Duration: {d['duration_ms'] / 1000:.1f}s")
        lines.append(f"LLM calls:          {t['llm_calls']}")
        lines.append(f"Image generations:  {t['image_generations']}")
        lines.append("")
        lines.append("Cost:")
        lines.append(f"  Known:   {cost['known_cauris']} cauris")
        lines.append(f"  Unknown: {cost['calls_with_unknown_cost']} calls")
        lines.append("")
        lines.append("Balance:")
        lines.append(f"  Before: {bal['before']}")
        lines.append(f"  After:  {bal['after']}")
        lines.append("")
        lines.append("Cache:")
        lines.append(f"  Hits:   {t['cache_hits']}")
        lines.append(f"  Misses: {t['cache_misses']}")
        lines.append("")
        lines.append(f"Retries: {t['retries']}")
        lines.append(f"Errors:  {t['errors']}")
        lines.append("")
        lines.append("Per stage:")
        for name, su in d["stages"].items():
            lines.append(
                f"  {name}: calls={su['calls']} ok={su['successes']} "
                f"err={su['errors']} retries={su['retries']} "
                f"dur={su['duration_ms']}ms cost={su['cost_cauris']}"
            )
        lines.append("=" * 50)
        return "\n".join(lines)
