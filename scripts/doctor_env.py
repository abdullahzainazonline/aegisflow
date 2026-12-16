#!/usr/bin/env python3
"""Cross-platform AegisFlow environment & configuration doctor."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

MIN_PYTHON = (3, 11)
RECOMMENDED_ENV_VARS = ("OPENAI_API_KEY", "OPENROUTER_API_KEY", "GEMINI_API_KEY", "TAVILY_API_KEY")


def check_python_version() -> tuple[bool, str]:
    """Verify the active Python interpreter meets the minimum version."""
    current = sys.version_info[:2]
    ok = current >= MIN_PYTHON
    return ok, f"Python {current[0]}.{current[1]} (required >= {MIN_PYTHON[0]}.{MIN_PYTHON[1]})"


def check_yaml_config(config_path: Path) -> tuple[bool, str]:
    """Validate that the YAML config file exists and parses with required top-level keys."""
    if not config_path.exists():
        return False, f"Missing config file: {config_path}"
    if yaml is None:
        return False, "PyYAML is not installed; run `pip install pyyaml`"
    try:
        data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"YAML parse error in {config_path}: {exc}"
    if not isinstance(data, dict):
        return False, f"Invalid YAML root type in {config_path}; expected mapping"
    required = ("config_version", "models", "loop_detection", "summarization")
    missing = [key for key in required if key not in data]
    if missing:
        return False, f"Missing required keys in {config_path}: {', '.join(missing)}"
    return True, f"Valid YAML config ({config_path.name}, {len(data.get('models', []))} models)"


def check_extensions_config(ext_path: Path) -> tuple[bool, str]:
    """Validate extensions_config.example.json structure."""
    if not ext_path.exists():
        return False, f"Missing extensions config: {ext_path}"
    try:
        data = json.loads(ext_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"JSON parse error in {ext_path}: {exc}"
    if not isinstance(data, dict) or "mcpServers" not in data or "skills" not in data:
        return False, f"Invalid extensions schema in {ext_path}"
    return True, f"Valid extensions config ({ext_path.name}, {len(data['mcpServers'])} MCP servers)"


def check_env_vars() -> tuple[bool, str]:
    """Report which recommended provider keys are present in the environment."""
    present = [var for var in RECOMMENDED_ENV_VARS if os.environ.get(var)]
    if not present:
        return True, "No LLM provider env vars set yet (ok for offline checks; set .env before running agents)"
    return True, f"Detected provider env vars: {', '.join(present)}"


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    config_file = root / ("config.yaml" if (root / "config.yaml").exists() else "config.example.yaml")
    ext_file = root / (
        "extensions_config.json" if (root / "extensions_config.json").exists() else "extensions_config.example.json"
    )

    checks = [
        ("python", *check_python_version()),
        ("yaml_config", *check_yaml_config(config_file)),
        ("extensions_config", *check_extensions_config(ext_file)),
        ("env_vars", *check_env_vars()),
    ]

    all_ok = True
    print("AegisFlow Environment Doctor")
    print("=" * 40)
    for name, ok, message in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {message}")
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
