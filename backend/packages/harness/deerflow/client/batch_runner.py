"""Concurrent batch execution helper around DeerFlowClient."""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Any, Callable

__all__ = ["BatchResult", "BatchRunner", "BatchTask"]


@dataclass(frozen=True)
class BatchTask:
    task_id: str
    prompt: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class BatchResult:
    task_id: str
    success: bool
    output: Any = None
    error: str | None = None
    latency_ms: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


class BatchRunner:
    """Executes multiple prompts concurrently with bounded worker threads and structured results."""

    def __init__(self, executor: Callable[[str], Any] | Any, max_workers: int = 4) -> None:
        self.executor = executor
        self.max_workers = max(1, max_workers)

    def _run_one(self, task: BatchTask) -> BatchResult:
        start = time.perf_counter()
        try:
            if callable(self.executor):
                output = self.executor(task.prompt)
            elif hasattr(self.executor, "chat"):
                output = self.executor.chat(task.prompt)
            else:
                raise TypeError("executor must be callable or expose a `.chat(prompt)` method")
            elapsed = round((time.perf_counter() - start) * 1000.0, 3)
            return BatchResult(
                task_id=task.task_id,
                success=True,
                output=output,
                latency_ms=elapsed,
                metadata=task.metadata,
            )
        except Exception as exc:
            elapsed = round((time.perf_counter() - start) * 1000.0, 3)
            return BatchResult(
                task_id=task.task_id,
                success=False,
                error=str(exc),
                latency_ms=elapsed,
                metadata=task.metadata,
            )

    def run_batch(self, tasks: list[BatchTask]) -> list[BatchResult]:
        """Run all tasks concurrently and return results ordered by the input task list."""
        if not tasks:
            return []

        results_by_id: dict[str, BatchResult] = {}
        with ThreadPoolExecutor(max_workers=min(self.max_workers, len(tasks))) as pool:
            future_map = {pool.submit(self._run_one, task): task.task_id for task in tasks}
            for future in as_completed(future_map):
                res = future.result()
                results_by_id[res.task_id] = res

        return [results_by_id[task.task_id] for task in tasks]
