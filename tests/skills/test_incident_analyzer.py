"""Unit tests for incident-root-cause-analyzer log parser."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "public" / "incident-root-cause-analyzer" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from parse_logs import parse_log_lines  # noqa: E402

SAMPLE_LOGS = [
    "2026-12-16T10:00:01Z INFO [gateway] Request accepted trace_id=tr-101",
    "2026-12-16T10:00:02Z ERROR [sandbox] Timeout after 5000ms trace_id=tr-101",
    "2026-12-16T10:00:03Z ERROR [gateway] Upstream 504 trace_id=tr-101",
    "2026-12-16T10:01:10Z ERROR [sandbox] Timeout after 6200ms trace_id=tr-102",
    "2026-12-16T10:01:15Z INFO [gateway] Healthcheck OK trace_id=tr-103",
]


class TestIncidentLogParser(unittest.TestCase):
    """Verify multi-service log clustering, timeline spikes, and trace correlation."""

    def test_parses_timeline_signatures_and_failing_traces(self) -> None:
        result = parse_log_lines(SAMPLE_LOGS)
        self.assertEqual(result["level_counts"]["ERROR"], 3)
        self.assertEqual(result["level_counts"]["INFO"], 2)

        self.assertEqual(
            result["anomaly_timeline"],
            [
                {"minute": "2026-12-16T10:00", "error_count": 2},
                {"minute": "2026-12-16T10:01", "error_count": 1},
            ],
        )
        top_sig = result["top_error_signatures"][0]
        self.assertIn("[sandbox] Timeout after", top_sig["signature"])
        self.assertEqual(top_sig["count"], 2)

        self.assertIn("tr-101", result["failing_traces"])
        self.assertNotIn("tr-103", result["failing_traces"])


if __name__ == "__main__":
    unittest.main()
