#!/usr/bin/env python3
"""Structured log parser and anomaly timeline builder for incident-root-cause-analyzer."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

LOG_LINE_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?)\s+"
    r"(?P<level>DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL)\s+"
    r"(?:\[(?P<service>[^\]]+)\]\s+)?(?P<msg>.*)$"
)
TRACE_ID_RE = re.compile(r"\b(?:trace_id|request_id|req_id)=([A-Za-z0-9\-_]+)")


def normalize_signature(message: str) -> str:
    """Collapse variable numbers, UUIDs, and trace IDs into a clusterable error signature."""
    cleaned = TRACE_ID_RE.sub("trace_id=<ID>", message)
    cleaned = re.sub(r"\b\d+\b", "<N>", cleaned)
    return cleaned.strip()


def parse_log_lines(lines: list[str]) -> dict[str, Any]:
    """Parse log lines into severity counts, minute-level error spikes, trace IDs, and signatures."""
    level_counts: Counter[str] = Counter()
    minute_errors: Counter[str] = Counter()
    error_signatures: Counter[str] = Counter()
    traces: defaultdict[str, list[dict[str, str]]] = defaultdict(list)

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        match = LOG_LINE_RE.match(line)
        if not match:
            continue
        ts = match.group("ts")
        level = "WARN" if match.group("level") == "WARNING" else match.group("level")
        service = match.group("service") or "unknown"
        msg = match.group("msg")

        level_counts[level] += 1
        if level in ("ERROR", "CRITICAL"):
            minute_bucket = ts[:16]
            minute_errors[minute_bucket] += 1
            error_signatures[f"[{service}] {normalize_signature(msg)}"] += 1

        trace_match = TRACE_ID_RE.search(msg)
        if trace_match:
            traces[trace_match.group(1)].append({"timestamp": ts, "service": service, "level": level, "message": msg})

    timeline = [{"minute": m, "error_count": c} for m, c in sorted(minute_errors.items())]
    top_signatures = [{"signature": sig, "count": cnt} for sig, cnt in error_signatures.most_common(10)]
    failing_traces = {
        tid: events for tid, events in traces.items() if any(ev["level"] in ("ERROR", "CRITICAL") for ev in events)
    }

    return {
        "level_counts": dict(level_counts),
        "anomaly_timeline": timeline,
        "top_error_signatures": top_signatures,
        "failing_traces": failing_traces,
    }


def parse_path(target: Path) -> dict[str, Any]:
    """Read a log file or all .log/.txt files in a directory and parse them."""
    lines: list[str] = []
    if target.is_dir():
        for file_path in sorted(target.rglob("*")):
            if file_path.is_file() and file_path.suffix.lower() in (".log", ".txt"):
                lines.extend(file_path.read_text(encoding="utf-8", errors="ignore").splitlines())
    else:
        lines.extend(target.read_text(encoding="utf-8", errors="ignore").splitlines())
    return parse_log_lines(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse multi-service logs for incident RCA.")
    parser.add_argument("target", type=Path, help="Log file or directory of log files")
    args = parser.parse_args()

    print(json.dumps(parse_path(args.target), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
