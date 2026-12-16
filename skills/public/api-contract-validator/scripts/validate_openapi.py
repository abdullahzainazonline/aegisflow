#!/usr/bin/env python3
"""OpenAPI 3.x specification linter and breaking-change diff checker."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

HTTP_METHODS = ("get", "post", "put", "patch", "delete", "options", "head")
MUTATING_METHODS = {"post", "put", "patch", "delete"}


def load_spec(path: Path) -> dict[str, Any]:
    """Load an OpenAPI YAML or JSON specification."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
    else:
        data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        raise ValueError(f"OpenAPI spec must be a mapping: {path}")
    return data


def lint_openapi(spec: dict[str, Any]) -> list[dict[str, str]]:
    """Return lint issues for missing metadata, response schemas, and unauthenticated mutating routes."""
    issues: list[dict[str, str]] = []
    version = str(spec.get("openapi", ""))
    if not version.startswith("3."):
        issues.append({"severity": "ERROR", "location": "openapi", "message": f"Expected OpenAPI 3.x, got {version!r}"})

    if "info" not in spec or not isinstance(spec["info"], dict):
        issues.append({"severity": "ERROR", "location": "info", "message": "Missing required `info` object"})

    paths = spec.get("paths")
    if not isinstance(paths, dict) or not paths:
        issues.append({"severity": "ERROR", "location": "paths", "message": "Missing or empty `paths` object"})
        return issues

    global_security = bool(spec.get("security"))
    for route, path_item in paths.items():
        if not isinstance(path_item, dict):
            continue
        for method in HTTP_METHODS:
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue
            loc = f"{method.upper()} {route}"

            # Check response schemas on 2xx responses
            responses = op.get("responses", {})
            if not isinstance(responses, dict) or not responses:
                issues.append({"severity": "ERROR", "location": loc, "message": "Operation defines no responses"})
            else:
                for code, resp in responses.items():
                    if str(code).startswith("2") and str(code) != "204":
                        content = resp.get("content", {}) if isinstance(resp, dict) else {}
                        has_schema = any(
                            isinstance(media, dict) and "schema" in media for media in content.values()
                        )
                        if not has_schema:
                            issues.append(
                                {
                                    "severity": "WARN",
                                    "location": f"{loc} ({code})",
                                    "message": "Success response is missing a `content.<mime>.schema` definition",
                                }
                            )

            # Check security on mutating routes
            if method in MUTATING_METHODS:
                op_security = op.get("security")
                if op_security == [] or (op_security is None and not global_security):
                    issues.append(
                        {
                            "severity": "WARN",
                            "location": loc,
                            "message": "Mutating endpoint has no security scheme declared",
                        }
                    )

    return issues


def diff_breaking_changes(baseline: dict[str, Any], current: dict[str, Any]) -> list[dict[str, str]]:
    """Detect removed endpoints/methods between baseline and current OpenAPI specs."""
    breaking: list[dict[str, str]] = []
    old_paths = baseline.get("paths", {})
    new_paths = current.get("paths", {})

    for route, old_item in old_paths.items():
        if route not in new_paths:
            breaking.append({"severity": "BREAKING", "location": route, "message": "Endpoint path removed"})
            continue
        new_item = new_paths[route]
        for method in HTTP_METHODS:
            if method in old_item and method not in new_item:
                breaking.append(
                    {
                        "severity": "BREAKING",
                        "location": f"{method.upper()} {route}",
                        "message": "HTTP method removed from endpoint",
                    }
                )
    return breaking


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate OpenAPI 3.x specs and check breaking changes.")
    parser.add_argument("spec", type=Path, help="Path to OpenAPI YAML/JSON file")
    parser.add_argument("--baseline", type=Path, default=None, help="Optional baseline spec for diffing")
    args = parser.parse_args()

    spec = load_spec(args.spec)
    issues = lint_openapi(spec)
    if args.baseline:
        issues.extend(diff_breaking_changes(load_spec(args.baseline), spec))

    print(json.dumps({"valid": not any(i["severity"] in ("ERROR", "BREAKING") for i in issues), "issues": issues}, indent=2))
    return 1 if any(i["severity"] in ("ERROR", "BREAKING") for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
