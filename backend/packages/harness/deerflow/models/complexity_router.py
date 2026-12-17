"""Complexity-aware task classifier and model tier router for AegisFlow."""

from __future__ import annotations

import re
from dataclasses import dataclass

DEEP_KEYWORDS = (
    "refactor",
    "architecture",
    "security",
    "vulnerability",
    "audit",
    "root cause",
    "postmortem",
    "openapi",
    "algorithm",
    "concurrency",
    "debug",
    "implement",
)
VISION_KEYWORDS = ("screenshot", "diagram", "image", "ui", "chart", "visual", "mockup")
CODE_BLOCK_RE = re.compile(r"```[\s\S]*?```")


@dataclass(frozen=True)
class RoutingDecision:
    tier: str
    score: float
    reason: str
    downgraded: bool = False


class ComplexityRouter:
    """Scores prompt complexity and selects an AegisFlow model tier."""

    def __init__(self, deep_threshold: float = 0.45) -> None:
        self.deep_threshold = deep_threshold

    def score_prompt(self, prompt: str, has_images: bool = False) -> float:
        """Return a normalized complexity score in [0.0, 1.0]."""
        if has_images:
            return 0.9
        text = prompt.lower()
        score = 0.0

        # Length signal
        word_count = len(text.split())
        if word_count >= 80:
            score += 0.35
        elif word_count >= 30:
            score += 0.2

        # Code block signal
        if CODE_BLOCK_RE.search(prompt):
            score += 0.25

        # Deep synthesis/coding keyword signal
        hits = sum(1 for kw in DEEP_KEYWORDS if kw in text)
        score += min(0.5, hits * 0.15)

        return min(1.0, round(score, 3))

    def route(self, prompt: str, has_images: bool = False) -> RoutingDecision:
        """Classify a task and select `vision-analyst`, `coder-reasoner`, or `planner-fast`."""
        lowered = prompt.lower()
        if has_images or any(kw in lowered for kw in VISION_KEYWORDS):
            return RoutingDecision(
                tier="vision-analyst",
                score=self.score_prompt(prompt, has_images=True),
                reason="Multimodal/visual task detected",
            )

        score = self.score_prompt(prompt, has_images=False)
        if score >= self.deep_threshold:
            return RoutingDecision(
                tier="coder-reasoner",
                score=score,
                reason=f"High complexity score ({score:.2f} >= {self.deep_threshold:.2f})",
            )

        return RoutingDecision(
            tier="planner-fast",
            score=score,
            reason=f"Lightweight planning/query score ({score:.2f} < {self.deep_threshold:.2f})",
        )
