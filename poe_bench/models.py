# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Typed schemas for PoE-Bench tasks, trials, trajectories, and leaderboard reports."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from poe_bench import __version__

Difficulty = Literal["easy", "medium", "hard"]
EvalMode = Literal["with-poe2", "no-tools"]
SandboxBackend = Literal["local", "docker"]


class TaskSpec(BaseModel):
    """Metadata describing one Terminal-Bench-style PoE2 execution task."""

    id: str
    title: str
    pillar: str
    difficulty: Difficulty
    patch: str = "latest"
    offline: bool = True
    timeout_sec: int = 240
    max_turns: int = 20
    tags: list[str] = Field(default_factory=list)
    stuck_modes_tested: list[str] = Field(default_factory=list)
    deliverables: list[str] = Field(default_factory=list)
    author: str = "lifan-builds"
    task_dir: Path = Field(exclude=True)
    instruction_path: Path = Field(exclude=True)
    workspace_dir: Path = Field(exclude=True)
    tests_path: Path = Field(exclude=True)
    solution_path: Path = Field(exclude=True)


class ToolEvent(BaseModel):
    """One tool invocation executed by an agent during a trial."""

    turn: int
    tool: str
    arguments: dict[str, Any]
    exit_code: int | None = None
    elapsed_sec: float = 0.0
    output_preview: str = ""
    is_error: bool = False


class VerifierCheck(BaseModel):
    """Result of one pytest verifier test case."""

    nodeid: str
    name: str
    outcome: Literal["passed", "failed", "error", "skipped"]
    message: str = ""


class VerifierResult(BaseModel):
    """Aggregate result of running tasks/<id>/tests/test_outputs.py."""

    passed: bool
    tests_passed: int
    tests_total: int
    partial_score: float
    elapsed_sec: float
    checks: list[VerifierCheck] = Field(default_factory=list)
    stdout_tail: str = ""
    stderr_tail: str = ""


class StuckDiagnostics(BaseModel):
    """Automatic diagnosis of how an agent succeeded or got stuck."""

    primary_failure: str | None = None
    signals: list[str] = Field(default_factory=list)
    repeated_commands: int = 0
    command_errors: int = 0
    poe2_calls: int = 0
    help_calls: int = 0
    missing_deliverables: list[str] = Field(default_factory=list)


class TrialResult(BaseModel):
    """Complete record of one (model, task) benchmark trial."""

    task_id: str
    pillar: str
    difficulty: Difficulty
    model: str
    family: str
    mode: EvalMode = "with-poe2"
    trial_index: int = 1
    timeout_scale: float = 1.0
    backend: SandboxBackend = "local"
    status: Literal["completed", "max_turns", "timeout", "api_error", "oracle"]
    passed: bool
    tests_passed: int
    tests_total: int
    partial_score: float
    turns: int
    tool_calls: int
    elapsed_sec: float
    llm_wait_sec: float = 0.0
    tool_exec_sec: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    final_message: str = ""
    error: str = ""
    diagnostics: StuckDiagnostics = Field(default_factory=StuckDiagnostics)
    verifier: VerifierResult | None = None
    events: list[ToolEvent] = Field(default_factory=list)


class BenchmarkRun(BaseModel):
    """Full persisted output of a multi-model benchmark run."""

    benchmark: str = "PoE-Bench"
    version: str = __version__
    patch: str = "latest"
    created_at: str
    base_url: str = ""
    models: list[str] = Field(default_factory=list)
    task_ids: list[str] = Field(default_factory=list)
    trials: list[TrialResult] = Field(default_factory=list)
