"""Unit tests for the db-migration-auditor SQL safety analyzer."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "public" / "db-migration-auditor" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_sql import audit_sql_text  # noqa: E402

RISKY_SQL = """
-- Example unsafe migration
DROP TABLE legacy_sessions;
ALTER TABLE users ADD COLUMN tenant_id UUID NOT NULL;
CREATE INDEX idx_users_email ON users (email);
DELETE FROM audit_logs;
"""

SAFE_SQL = """
CREATE INDEX CONCURRENTLY idx_users_email ON users (email);
ALTER TABLE users ADD COLUMN bio TEXT DEFAULT '';
"""


class TestDbMigrationAuditor(unittest.TestCase):
    """Verify SQL migration safety rules detect risky DDL/DML."""

    def test_flags_risky_statements(self) -> None:
        findings = audit_sql_text(RISKY_SQL, filename="001_risky.sql")
        rules = {f.rule for f in findings}
        self.assertIn("destructive-drop", rules)
        self.assertIn("not-null-no-default", rules)
        self.assertIn("non-concurrent-index", rules)
        self.assertIn("unbounded-delete", rules)

    def test_safe_sql_produces_no_findings(self) -> None:
        self.assertEqual(audit_sql_text(SAFE_SQL, filename="002_safe.sql"), [])


if __name__ == "__main__":
    unittest.main()
