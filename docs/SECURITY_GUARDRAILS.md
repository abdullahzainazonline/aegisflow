# AegisFlow Security Guardrails & Cost Governance (`v1.1.0`)

## Prompt-Injection Scanning (`prompt_guard.py`)

`deerflow.security.scan_prompt_injection(text)` checks user prompts and tool outputs against deterministic rules:

- `ignore-instructions` — Instruction override attempts
- `system-override` — Safety/guardrail bypass attempts
- `role-hijack` — Unrestricted persona escalation
- `secret-exfil` — System prompt, `.env`, or API key exfiltration attempts

## Per-Tier Cost Estimation (`cost.py`)

`estimate_summary_cost(summary)` converts `TelemetryCollector.get_summary()` token buckets into USD cost breakdowns across `planner-fast`, `coder-reasoner`, and `vision-analyst`.

## Latency SLA & Routing Overrides (`sla.py`, `routing_policy.py`)

`SLATracker` records rolling operation latency samples and reports `p50_ms`, `p95_ms`, and `p99_ms`. `apply_routing_policy()` can automatically downgrade `coder-reasoner` to `planner-fast` when `p95_ms` exceeds the configured SLA ceiling or when `low_latency_mode` is active.
