"""Benchmark configuration schema for the AegisFlow evaluation suite."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

EVALS_ROOT = Path(__file__).resolve().parent
DEFAULT_DATASET_PATH = EVALS_ROOT / "datasets" / "golden_tasks.json"
DEFAULT_RESULTS_DIR = EVALS_ROOT / "results"


@dataclass(frozen=True)
class EvalConfig:
    """Configuration for running AegisFlow deterministic benchmarks."""

    dataset_path: Path = DEFAULT_DATASET_PATH
    results_dir: Path = DEFAULT_RESULTS_DIR
    dry_run: bool = True
    pass_threshold: float = 0.85
    domains: tuple[str, ...] = field(
        default=(
            "security_audit",
            "openapi_validation",
            "adr_synthesis",
            "incident_rca",
        )
    )
    model_tiers: tuple[str, ...] = ("planner-fast", "coder-reasoner")
