"""Per-tier token cost estimation for AegisFlow telemetry."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

DEFAULT_TIER_PRICING_USD: dict[str, tuple[float, float]] = {
    # (input_per_million, output_per_million)
    "planner-fast": (0.15, 0.60),
    "coder-reasoner": (2.50, 10.00),
    "vision-analyst": (2.50, 10.00),
}


@dataclass(frozen=True)
class CostBreakdown:
    currency: str
    total_usd: float
    by_tier: dict[str, float]


def estimate_tier_cost(
    model_tier: str,
    input_tokens: int,
    output_tokens: int,
    pricing: dict[str, tuple[float, float]] | None = None,
) -> float:
    """Estimate USD cost for a single model tier's input and output tokens."""
    table = pricing or DEFAULT_TIER_PRICING_USD
    in_rate, out_rate = table.get(model_tier, table["planner-fast"])
    cost = (max(0, input_tokens) / 1_000_000.0) * in_rate + (max(0, output_tokens) / 1_000_000.0) * out_rate
    return round(cost, 6)


def estimate_summary_cost(
    telemetry_summary: dict[str, Any],
    pricing: dict[str, tuple[float, float]] | None = None,
) -> CostBreakdown:
    """Compute a CostBreakdown from TelemetryCollector.get_summary() output."""
    tokens_by_tier = telemetry_summary.get("tokens_by_tier", {})
    by_tier: dict[str, float] = {}
    for tier, bucket in tokens_by_tier.items():
        if not isinstance(bucket, dict):
            continue
        by_tier[tier] = estimate_tier_cost(
            tier,
            int(bucket.get("input_tokens", 0)),
            int(bucket.get("output_tokens", 0)),
            pricing=pricing,
        )
    return CostBreakdown(
        currency="USD",
        total_usd=round(sum(by_tier.values()), 6),
        by_tier=by_tier,
    )
