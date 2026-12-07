# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Task discovery and schema validation for PoE-Bench."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

from poe_bench.models import TaskSpec

REPO_ROOT = Path(__file__).resolve().parent.parent


def resolve_default_tasks_dir() -> Path:
    env_dir = os.environ.get("POE_BENCH_TASKS_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    for cand in (REPO_ROOT / "tasks", Path("/opt/poe-bench/tasks"), Path.cwd() / "tasks"):
        if cand.is_dir():
            return cand.resolve()
    return (REPO_ROOT / "tasks").resolve()


DEFAULT_TASKS_DIR = resolve_default_tasks_dir()


def load_task(task_dir: Path) -> TaskSpec:
    """Load and validate one Terminal-Bench-style task directory."""
    yaml_path = task_dir / "task.yaml"
    if not yaml_path.exists():
        raise FileNotFoundError(f"Missing task.yaml in {task_dir}")
    raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Invalid task.yaml mapping in {yaml_path}")

    instruction_path = task_dir / "instruction.md"
    workspace_dir = task_dir / "workspace"
    tests_path = task_dir / "tests" / "test_outputs.py"
    solution_path = task_dir / "solution" / "solve.sh"

    for req_path, kind in [
        (instruction_path, "file"),
        (workspace_dir, "dir"),
        (tests_path, "file"),
        (solution_path, "file"),
    ]:
        if kind == "file" and not req_path.is_file():
            raise FileNotFoundError(f"Task {task_dir.name} missing required file: {req_path}")
        if kind == "dir" and not req_path.is_dir():
            raise FileNotFoundError(f"Task {task_dir.name} missing required directory: {req_path}")

    return TaskSpec(
        **raw,
        task_dir=task_dir.resolve(),
        instruction_path=instruction_path.resolve(),
        workspace_dir=workspace_dir.resolve(),
        tests_path=tests_path.resolve(),
        solution_path=solution_path.resolve(),
    )


def discover_tasks(
    tasks_dir: Path | None = None,
    only_ids: list[str] | None = None,
) -> list[TaskSpec]:
    """Discover all tasks sorted by directory name, optionally filtered by task ID."""
    root = (tasks_dir or DEFAULT_TASKS_DIR).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Tasks directory not found: {root}")

    specs: list[TaskSpec] = []
    seen: set[str] = set()
    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if not (child / "task.yaml").exists():
            continue
        spec = load_task(child)
        if spec.id in seen:
            raise ValueError(f"Duplicate task id: {spec.id}")
        seen.add(spec.id)
        specs.append(spec)

    if only_ids:
        wanted = set(only_ids)
        filtered = [s for s in specs if s.id in wanted or s.task_dir.name in wanted]
        missing = wanted - ({s.id for s in filtered} | {s.task_dir.name for s in filtered})
        if missing:
            raise ValueError(f"Unknown task id(s): {sorted(missing)}")
        return filtered
    return specs
