"""Unit tests for api-contract-validator OpenAPI linter and fuzz payload generator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "public" / "api-contract-validator" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from generate_fuzz_cases import generate_cases_for_spec  # noqa: E402
from validate_openapi import diff_breaking_changes, lint_openapi  # noqa: E402

VALID_SPEC = {
    "openapi": "3.1.0",
    "info": {"title": "AegisFlow API", "version": "1.0.0"},
    "security": [{"bearerAuth": []}],
    "paths": {
        "/runs": {
            "post": {
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "prompt": {"type": "string", "minLength": 3},
                                    "max_steps": {"type": "integer", "minimum": 1, "maximum": 50},
                                },
                            }
                        }
                    }
                },
                "responses": {
                    "200": {
                        "description": "OK",
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    }
                },
            }
        }
    },
}

BROKEN_SPEC = {
    "openapi": "2.0",
    "paths": {
        "/items": {
            "delete": {
                "responses": {
                    "200": {"description": "Deleted without schema"},
                }
            }
        }
    },
}


class TestApiContractValidator(unittest.TestCase):
    """Validate OpenAPI linting, breaking diff checks, and fuzz generation."""

    def test_valid_spec_has_no_issues(self) -> None:
        self.assertEqual(lint_openapi(VALID_SPEC), [])

    def test_broken_spec_flags_version_info_schema_and_auth(self) -> None:
        issues = lint_openapi(BROKEN_SPEC)
        severities = {i["severity"] for i in issues}
        self.assertIn("ERROR", severities)
        self.assertIn("WARN", severities)

    def test_diff_detects_removed_endpoint(self) -> None:
        breaking = diff_breaking_changes(VALID_SPEC, BROKEN_SPEC)
        self.assertEqual(len(breaking), 1)
        self.assertEqual(breaking[0]["severity"], "BREAKING")

    def test_fuzz_generator_produces_variants(self) -> None:
        endpoints = generate_cases_for_spec(VALID_SPEC)
        self.assertEqual(len(endpoints), 1)
        self.assertEqual(endpoints[0]["endpoint"], "POST /runs")
        self.assertGreaterEqual(len(endpoints[0]["cases"]), 4)


if __name__ == "__main__":
    unittest.main()
