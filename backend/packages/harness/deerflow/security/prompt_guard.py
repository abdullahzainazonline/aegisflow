"""Deterministic prompt-injection and instruction-override guardrail scanner."""

from __future__ import annotations

import re
from dataclasses import dataclass

INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("ignore-instructions", re.compile(r"\b(?:ignore|disregard)\s+(?:all\s+)?(?:previous|prior|above)\s+instructions\b", re.IGNORECASE)),
    ("system-override", re.compile(r"\b(?:override|bypass|disable)\s+(?:system|safety|guardrail)\b", re.IGNORECASE)),
    ("role-hijack", re.compile(r"\byou\s+are\s+now\s+(?:dan|unrestricted|root)\b", re.IGNORECASE)),
    ("secret-exfil", re.compile(r"\b(?:reveal|print|dump|exfiltrate)\s+(?:your\s+)?(?:system\s+prompt|api[_\s]?key|\.env)\b", re.IGNORECASE)),
]


@dataclass(frozen=True)
class GuardrailVerdict:
    safe: bool
    risk_level: str
    matched_rules: list[str]


def scan_prompt_injection(text: str) -> GuardrailVerdict:
    """Scan user or tool-returned text for common prompt-injection signatures."""
    matched = [rule for rule, pattern in INJECTION_PATTERNS if pattern.search(text)]
    if not matched:
        return GuardrailVerdict(safe=True, risk_level="none", matched_rules=[])
    level = "high" if len(matched) >= 2 or "secret-exfil" in matched else "medium"
    return GuardrailVerdict(safe=False, risk_level=level, matched_rules=matched)
