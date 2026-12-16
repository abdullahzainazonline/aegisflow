---
name: incident-root-cause-analyzer
description: Correlate multi-service logs, cluster recurring error signatures, extract distributed trace IDs, build anomaly timelines, and generate blameless postmortem reports.
---

# Incident Root-Cause Analyzer

Use this skill when the user provides service logs, stack traces, or incident timelines and asks for root-cause analysis (RCA) or a postmortem.

## Workflow

1. **Parse & Cluster Logs**
   - Run `python scripts/parse_logs.py <log_file_or_dir>` to extract:
     - Severity counts (`ERROR`, `CRITICAL`, `WARN`)
     - Error spike windows grouped by minute
     - Correlated `trace_id` / `request_id` values across services
     - Top recurring error signatures

2. **Identify Blast Radius & Root Cause**
   - Trace the earliest failing `trace_id` or first spike minute to separate the triggering fault from downstream cascade errors.

3. **Generate Blameless Postmortem**
   - Summarize: Executive Impact, Root Cause, Anomaly Timeline, Detection Gaps, and Action Items (with owners and priorities).
