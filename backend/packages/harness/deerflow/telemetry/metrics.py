"""Thread-safe execution timing and token counter collector for AegisFlow."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Any


@dataclass
class _LatencyBucket:
    count: int = 0
    total_ms: float = 0.0
    min_ms: float = float("inf")
    max_ms: float = 0.0

    def record(self, duration_ms: float) -> None:
        duration = max(0.0, float(duration_ms))
        self.count += 1
        self.total_ms += duration
        if duration < self.min_ms:
            self.min_ms = duration
        if duration > self.max_ms:
            self.max_ms = duration

    def to_dict(self) -> dict[str, float | int]:
        avg_ms = self.total_ms / self.count if self.count else 0.0
        return {
            "count": self.count,
            "total_ms": round(self.total_ms, 3),
            "avg_ms": round(avg_ms, 3),
            "min_ms": round(self.min_ms, 3) if self.count else 0.0,
            "max_ms": round(self.max_ms, 3),
        }


@dataclass
class _TokenBucket:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0

    def record(self, input_tokens: int, output_tokens: int) -> None:
        self.calls += 1
        self.input_tokens += max(0, int(input_tokens))
        self.output_tokens += max(0, int(output_tokens))

    def to_dict(self) -> dict[str, int]:
        return {
            "calls": self.calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.input_tokens + self.output_tokens,
        }


@dataclass
class TelemetryCollector:
    """Collects per-node, per-subagent latency and per-tier token usage."""

    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)
    _nodes: dict[str, _LatencyBucket] = field(default_factory=dict, init=False)
    _subagents: dict[str, _LatencyBucket] = field(default_factory=dict, init=False)
    _tokens: dict[str, _TokenBucket] = field(default_factory=dict, init=False)

    def record_node_latency(self, node_name: str, duration_ms: float) -> None:
        """Record execution duration in milliseconds for a graph/middleware node."""
        with self._lock:
            bucket = self._nodes.setdefault(node_name, _LatencyBucket())
            bucket.record(duration_ms)

    def record_subagent_latency(self, subagent_name: str, duration_ms: float) -> None:
        """Record execution duration in milliseconds for a subagent invocation."""
        with self._lock:
            bucket = self._subagents.setdefault(subagent_name, _LatencyBucket())
            bucket.record(duration_ms)

    def record_tokens(self, model_tier: str, input_tokens: int = 0, output_tokens: int = 0) -> None:
        """Accumulate input and output token counts for a model tier."""
        with self._lock:
            bucket = self._tokens.setdefault(model_tier, _TokenBucket())
            bucket.record(input_tokens, output_tokens)

    def get_summary(self) -> dict[str, Any]:
        """Return a JSON-serializable snapshot of all collected metrics."""
        with self._lock:
            total_input = sum(b.input_tokens for b in self._tokens.values())
            total_output = sum(b.output_tokens for b in self._tokens.values())
            return {
                "service": "aegisflow",
                "nodes": {name: bucket.to_dict() for name, bucket in sorted(self._nodes.items())},
                "subagents": {name: bucket.to_dict() for name, bucket in sorted(self._subagents.items())},
                "tokens_by_tier": {tier: bucket.to_dict() for tier, bucket in sorted(self._tokens.items())},
                "totals": {
                    "node_invocations": sum(b.count for b in self._nodes.values()),
                    "subagent_invocations": sum(b.count for b in self._subagents.values()),
                    "input_tokens": total_input,
                    "output_tokens": total_output,
                    "total_tokens": total_input + total_output,
                },
            }

    def reset(self) -> None:
        """Clear all recorded metrics."""
        with self._lock:
            self._nodes.clear()
            self._subagents.clear()
            self._tokens.clear()


_DEFAULT_COLLECTOR = TelemetryCollector()


def get_telemetry_collector() -> TelemetryCollector:
    """Return the process-wide TelemetryCollector singleton."""
    return _DEFAULT_COLLECTOR
