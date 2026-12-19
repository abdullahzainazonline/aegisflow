"""Latency- and policy-aware routing hint overrides for AegisFlow."""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["RoutingPolicyOverride", "apply_routing_policy"]


@dataclass(frozen=True)
class RoutingPolicyOverride:
    tier: str
    reason: str
    overridden: bool


def apply_routing_policy(
    suggested_tier: str,
    *,
    preferred_tier: str | None = None,
    low_latency_mode: bool = False,
    p95_latency_ms: float | None = None,
    p95_ceiling_ms: float = 2500.0,
) -> RoutingPolicyOverride:
    """Apply explicit user preference or latency-SLA downgrade overrides to a routed tier."""
    if preferred_tier:
        return RoutingPolicyOverride(
            tier=preferred_tier,
            reason=f"Explicit policy override to `{preferred_tier}`",
            overridden=preferred_tier != suggested_tier,
        )

    if low_latency_mode and suggested_tier != "planner-fast":
        return RoutingPolicyOverride(
            tier="planner-fast",
            reason="Low-latency mode active; downgraded to `planner-fast`",
            overridden=True,
        )

    if p95_latency_ms is not None and p95_latency_ms > p95_ceiling_ms and suggested_tier == "coder-reasoner":
        return RoutingPolicyOverride(
            tier="planner-fast",
            reason=f"Observed p95 ({p95_latency_ms:.0f}ms) exceeded SLA ceiling ({p95_ceiling_ms:.0f}ms)",
            overridden=True,
        )

    return RoutingPolicyOverride(
        tier=suggested_tier,
        reason="No policy override triggered",
        overridden=False,
    )
