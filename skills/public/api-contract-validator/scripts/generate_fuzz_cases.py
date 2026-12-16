#!/usr/bin/env python3
"""Generate synthetic boundary and edge-case payloads from OpenAPI JSON Schemas."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from validate_openapi import HTTP_METHODS, load_spec


def fuzz_values_for_schema(schema: dict[str, Any]) -> list[Any]:
    """Return representative boundary/edge-case values for a JSON Schema property."""
    schema_type = schema.get("type", "string")
    if "enum" in schema and isinstance(schema["enum"], list) and schema["enum"]:
        return [schema["enum"][0], "__INVALID_ENUM__"]
    if schema_type == "string":
        min_len = int(schema.get("minLength", 0))
        return ["", "a" * max(1, min_len), "x" * 512]
    if schema_type in ("integer", "number"):
        minimum = schema.get("minimum", 0)
        maximum = schema.get("maximum", 1000)
        return [minimum, maximum, -1, 0]
    if schema_type == "boolean":
        return [True, False]
    if schema_type == "array":
        return [[], ["__boundary__"]]
    if schema_type == "object":
        return [{}]
    return [None]


def generate_cases_for_spec(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Produce edge-case request body payloads for all operations with JSON requestBodies."""
    cases: list[dict[str, Any]] = []
    for route, path_item in spec.get("paths", {}).items():
        if not isinstance(path_item, dict):
            continue
        for method in HTTP_METHODS:
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue
            req_body = op.get("requestBody", {})
            content = req_body.get("content", {}) if isinstance(req_body, dict) else {}
            json_media = content.get("application/json", {})
            schema = json_media.get("schema", {}) if isinstance(json_media, dict) else {}
            props = schema.get("properties", {}) if isinstance(schema, dict) else {}
            if not props:
                continue

            base_payload = {k: fuzz_values_for_schema(v)[0] for k, v in props.items() if isinstance(v, dict)}
            variants: list[dict[str, Any]] = [{"label": "minimal_boundary", "payload": base_payload}]
            for prop_name, prop_schema in props.items():
                if not isinstance(prop_schema, dict):
                    continue
                for idx, candidate in enumerate(fuzz_values_for_schema(prop_schema)[1:], start=1):
                    mutated = dict(base_payload)
                    mutated[prop_name] = candidate
                    variants.append({"label": f"{prop_name}_edge_{idx}", "payload": mutated})

            cases.append({"endpoint": f"{method.upper()} {route}", "cases": variants})
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate edge-case payloads from an OpenAPI spec.")
    parser.add_argument("spec", type=Path, help="Path to OpenAPI YAML/JSON file")
    args = parser.parse_args()

    spec = load_spec(args.spec)
    print(json.dumps({"endpoints": generate_cases_for_spec(spec)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
