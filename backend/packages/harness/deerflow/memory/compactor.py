"""Memory category weighting, confidence pruning, and deduplication for AegisFlow."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

__all__ = ["CATEGORY_WEIGHTS", "CompactionStats", "compact_memory_entries", "normalize_fact", "weighted_confidence"]

CATEGORY_WEIGHTS: dict[str, float] = {
    "security_policy": 1.25,
    "architecture": 1.15,
    "preference": 1.0,
    "workflow": 0.95,
    "ephemeral": 0.7,
}


@dataclass(frozen=True)
class CompactionStats:
    input_count: int
    output_count: int
    pruned_low_confidence: int
    deduplicated: int


def normalize_fact(text: str) -> str:
    """Normalize whitespace and casing for duplicate detection."""
    return re.sub(r"\s+", " ", text.strip().lower())


def weighted_confidence(entry: dict[str, Any]) -> float:
    """Compute category-weighted confidence score in [0.0, 1.5]."""
    raw_conf = float(entry.get("confidence", 0.5))
    category = str(entry.get("category", "preference"))
    weight = CATEGORY_WEIGHTS.get(category, 1.0)
    return round(raw_conf * weight, 4)


def compact_memory_entries(
    entries: list[dict[str, Any]],
    min_confidence: float = 0.45,
    max_entries: int | None = None,
) -> tuple[list[dict[str, Any]], CompactionStats]:
    """Filter low-confidence entries, deduplicate normalized content, and rank by weighted score."""
    pruned = 0
    deduplicated = 0
    best_by_key: dict[str, dict[str, Any]] = {}

    for entry in entries:
        score = weighted_confidence(entry)
        if score < min_confidence:
            pruned += 1
            continue
        key = normalize_fact(str(entry.get("content", "")))
        if not key:
            pruned += 1
            continue
        existing = best_by_key.get(key)
        if existing is None:
            best_by_key[key] = {**entry, "weighted_confidence": score}
        else:
            deduplicated += 1
            if score > float(existing.get("weighted_confidence", 0.0)):
                best_by_key[key] = {**entry, "weighted_confidence": score}

    ranked = sorted(
        best_by_key.values(),
        key=lambda item: float(item.get("weighted_confidence", 0.0)),
        reverse=True,
    )
    if max_entries is not None and max_entries >= 0:
        ranked = ranked[:max_entries]

    stats = CompactionStats(
        input_count=len(entries),
        output_count=len(ranked),
        pruned_low_confidence=pruned,
        deduplicated=deduplicated,
    )
    return ranked, stats
