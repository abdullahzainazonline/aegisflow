"""SLA latency percentile tracker for AegisFlow nodes and subagents."""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass, field


def _percentile(sorted_values: list[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    idx = max(0, min(len(sorted_values) - 1, math.ceil((pct / 100.0) * len(sorted_values)) - 1))
    return round(sorted_values[idx], 3)


@dataclass
class SLATracker:
    """Tracks recent latency samples and computes p50/p95/p99 compliance."""

    max_samples: int = 500
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)
    _samples: dict[str, list[float]] = field(default_factory=dict, init=False)

    def record(self, operation: str, latency_ms: float) -> None:
        """Append a latency measurement in milliseconds for an operation."""
        value = max(0.0, float(latency_ms))
        with self._lock:
            bucket = self._samples.setdefault(operation, [])
            bucket.append(value)
            if len(bucket) > self.max_samples:
                del bucket[:-self.max_samples]

    def percentiles(self, operation: str) -> dict[str, float | int]:
        """Return count, p50, p95, and p99 latency statistics for an operation."""
        with self._lock:
            values = sorted(self._samples.get(operation, []))
        return {
            "count": len(values),
            "p50_ms": _percentile(values, 50.0),
            "p95_ms": _percentile(values, 95.0),
            "p99_ms": _percentile(values, 99.0),
        }

    def check_sla(self, operation: str, p95_limit_ms: float) -> bool:
        """Return True if the operation's p95 latency is within p95_limit_ms."""
        stats = self.percentiles(operation)
        return float(stats["p95_ms"]) <= float(p95_limit_ms)

    def clear(self, operation: str | None = None) -> None:
        """Clear one operation's samples or all samples for a fresh measurement window."""
        with self._lock:
            if operation is None:
                self._samples.clear()
            else:
                self._samples.pop(operation, None)
