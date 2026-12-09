# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Benchmark orchestration, oracle execution, stuck-mode diagnosis, pass^k, and checkpointing."""

from __future__ import annotations

import concurrent.futures
import json
import re
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from poe_bench.agent import run_agent_loop
from poe_bench.models import (
    BenchmarkRun,
    EvalMode,
    SandboxBackend,
    StuckDiagnostics,
    TaskSpec,
    ToolEvent,
    TrialResult,
    VerifierResult,
)
from poe_bench.sandbox import TrialSandbox
from poe_bench.verifier import run_verifier


def classify_model_family(model: str) -> str:
    """Group model IDs into high-level family names for reporting."""
    low = model.lower()
    if low.startswith("gemini"):
        return "Gemini"
    if low.startswith(("gpt-", "o1", "o3", "o4", "chatgpt")):
        return "GPT"
    if low.startswith("claude"):
        return "Claude"
    if low == "oracle":
        return "Oracle"
    return "Other"


def diagnose_trial(
    task: TaskSpec,
    sandbox: TrialSandbox,
    status: str,
    events: list[ToolEvent],
    verifier: VerifierResult | None,
    *,
    mode: EvalMode = "with-poe2",
) -> StuckDiagnostics:
    """Inspect trajectory events and workspace artifacts to classify stuck/failure modes."""
    signals: list[str] = []
    command_errors = 0
    poe2_calls = 0
    help_calls = 0
    seen_failed_cmds: dict[str, int] = {}
    repeated_commands = 0
    poe2_flag_errors = 0

    for ev in events:
        if ev.tool == "run_command":
            cmd = str(ev.arguments.get("command") or "").strip()
            norm_cmd = re.sub(r"\s+", " ", cmd)
            if re.search(r"\bpoe2\b", norm_cmd):
                poe2_calls += 1
            if "--help" in norm_cmd or " -h" in norm_cmd:
                help_calls += 1
            if ev.is_error or (ev.exit_code is not None and ev.exit_code != 0):
                command_errors += 1
                seen_failed_cmds[norm_cmd] = seen_failed_cmds.get(norm_cmd, 0) + 1
                if seen_failed_cmds[norm_cmd] >= 2:
                    repeated_commands += 1
                if re.search(r"\bpoe2\b", norm_cmd) and any(
                    tok in ev.output_preview.lower()
                    for tok in (
                        "no such option",
                        "no such command",
                        "usage:",
                        "invalid value",
                        "missing option",
                    )
                ):
                    poe2_flag_errors += 1

    missing_deliverables: list[str] = []
    invalid_json_deliverables: list[str] = []
    for rel in task.deliverables:
        p = sandbox.workspace_dir / rel
        if not p.exists():
            missing_deliverables.append(rel)
        elif p.is_file() and p.suffix == ".json":
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                invalid_json_deliverables.append(rel)

    if status == "timeout":
        signals.append("timeout")
    if status == "max_turns":
        signals.append("max_turns_exhausted")
    if status == "api_error":
        signals.append("api_error")
    if repeated_commands > 0:
        signals.append("repeated_command_loop")
    if poe2_flag_errors >= 2:
        signals.append("cli_flag_confusion")
    if poe2_calls == 0 and status != "oracle" and mode == "with-poe2":
        signals.append("engine_bypass_hallucination")
    if missing_deliverables:
        signals.append("missing_deliverable")
    if invalid_json_deliverables:
        signals.append("invalid_json_or_schema")

    passed = bool(verifier and verifier.passed)
    primary_failure: str | None = None
    if not passed:
        if status == "api_error":
            primary_failure = "api_error"
        elif status == "timeout":
            primary_failure = "timeout"
        elif status == "max_turns":
            primary_failure = "max_turns_exhausted"
        elif missing_deliverables:
            primary_failure = "missing_deliverable"
        elif invalid_json_deliverables:
            primary_failure = "invalid_json_or_schema"
        elif poe2_calls == 0 and mode == "with-poe2":
            primary_failure = "engine_bypass_hallucination"
        elif repeated_commands >= 2:
            primary_failure = "repeated_command_loop"
        elif poe2_flag_errors >= 3:
            primary_failure = "cli_flag_confusion"
        else:
            primary_failure = "domain_logic_error"
            signals.append("domain_logic_error")

    return StuckDiagnostics(
        primary_failure=primary_failure,
        signals=signals,
        repeated_commands=repeated_commands,
        command_errors=command_errors,
        poe2_calls=poe2_calls,
        help_calls=help_calls,
        missing_deliverables=missing_deliverables,
    )


def run_oracle_task(task: TaskSpec, poe2_bin: Path | None = None) -> TrialResult:
    """Run the task's reference solution/solve.sh and verify 100% pass rate."""
    t0 = time.monotonic()
    with TrialSandbox(task, poe2_bin=poe2_bin, strict_isolation=False) as sandbox:
        rc, stdout, stderr = sandbox.run_shell(
            f'bash "{task.solution_path}"',
            timeout_sec=task.timeout_sec,
            bypass_isolation=True,
        )
        ev = ToolEvent(
            turn=1,
            tool="oracle_solve_sh",
            arguments={"script": str(task.solution_path.name)},
            exit_code=rc,
            elapsed_sec=round(time.monotonic() - t0, 2),
            output_preview=(stdout + "\n" + stderr).strip()[:400],
            is_error=rc != 0,
        )
        verifier = run_verifier(task, sandbox)
        diag = diagnose_trial(task, sandbox, "oracle", [ev], verifier)
        return TrialResult(
            task_id=task.id,
            pillar=task.pillar,
            difficulty=task.difficulty,
            model="oracle",
            family="Oracle",
            mode="with-poe2",
            trial_index=1,
            status="oracle",
            passed=verifier.passed and rc == 0,
            tests_passed=verifier.tests_passed,
            tests_total=verifier.tests_total,
            partial_score=verifier.partial_score if rc == 0 else 0.0,
            turns=1,
            tool_calls=1,
            elapsed_sec=round(time.monotonic() - t0, 2),
            error="" if rc == 0 else f"solve.sh exited {rc}: {stderr[-500:]}",
            diagnostics=diag,
            verifier=verifier,
            events=[ev],
        )


def run_model_task(
    task: TaskSpec,
    *,
    model: str,
    base_url: str,
    api_key: str,
    mode: EvalMode = "with-poe2",
    trial_index: int = 1,
    timeout_scale: float = 1.0,
    backend: SandboxBackend = "local",
    docker_image: str = "poe-bench:latest",
    poe2_bin: Path | None = None,
    max_turns: int | None = None,
    timeout_sec: int | None = None,
    request_timeout_sec: float = 150.0,
) -> TrialResult:
    """Execute one (model, task, mode, trial_index) run in an isolated sandbox."""
    with TrialSandbox(
        task,
        poe2_bin=poe2_bin,
        enable_poe2=(mode == "with-poe2"),
        strict_isolation=True,
        backend=backend,
        docker_image=docker_image,
    ) as sandbox:
        run_info = run_agent_loop(
            task,
            sandbox,
            model=model,
            base_url=base_url,
            api_key=api_key,
            mode=mode,
            max_turns=max_turns,
            timeout_sec=timeout_sec,
            timeout_scale=timeout_scale,
            request_timeout_sec=request_timeout_sec,
        )
        verifier = run_verifier(task, sandbox)
        diag = diagnose_trial(
            task,
            sandbox,
            run_info["status"],
            run_info["events"],
            verifier,
            mode=mode,
        )
        return TrialResult(
            task_id=task.id,
            pillar=task.pillar,
            difficulty=task.difficulty,
            model=model,
            family=classify_model_family(model),
            mode=mode,
            trial_index=trial_index,
            timeout_scale=timeout_scale,
            backend=backend,
            status=run_info["status"],
            passed=verifier.passed,
            tests_passed=verifier.tests_passed,
            tests_total=verifier.tests_total,
            partial_score=verifier.partial_score,
            turns=run_info["turns"],
            tool_calls=run_info["tool_calls"],
            elapsed_sec=run_info["elapsed_sec"],
            llm_wait_sec=run_info.get("llm_wait_sec", 0.0),
            tool_exec_sec=run_info.get("tool_exec_sec", 0.0),
            prompt_tokens=run_info["prompt_tokens"],
            completion_tokens=run_info["completion_tokens"],
            total_tokens=run_info["total_tokens"],
            final_message=run_info["final_message"][:1500],
            error=run_info["error"],
            diagnostics=diag,
            verifier=verifier,
            events=run_info["events"],
        )


def _save_run_atomic(run: BenchmarkRun, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(out_path.suffix + ".tmp")
    tmp.write_text(run.model_dump_json(indent=2), encoding="utf-8")
    tmp.replace(out_path)


def execute_benchmark_matrix(
    tasks: list[TaskSpec],
    models: list[str],
    *,
    base_url: str,
    api_key: str,
    out_path: Path,
    mode: EvalMode = "with-poe2",
    trials_per_task: int = 1,
    timeout_scale: float = 1.0,
    backend: SandboxBackend = "local",
    docker_image: str = "poe-bench:latest",
    poe2_bin: Path | None = None,
    workers: int = 3,
    resume: bool = True,
    retry_errors: bool = True,
    max_turns: int | None = None,
    timeout_sec: int | None = None,
    request_timeout_sec: float = 150.0,
    on_trial_done: Any = None,
) -> BenchmarkRun:
    """Run all (model, task, mode, trial_index) jobs with concurrency and checkpointing."""
    existing_by_key: dict[tuple[str, str, str, int], TrialResult] = {}
    if resume and out_path.is_file():
        try:
            prev = BenchmarkRun.model_validate_json(out_path.read_text(encoding="utf-8"))
            for tr in prev.trials:
                if retry_errors and tr.status == "api_error":
                    continue
                existing_by_key[(tr.model, tr.task_id, tr.mode, tr.trial_index)] = tr
        except (OSError, ValueError, ValidationError):
            pass

    all_models = list(dict.fromkeys([*models, *(k[0] for k in existing_by_key)]))
    all_task_ids = sorted(set([t.id for t in tasks] + [k[1] for k in existing_by_key]))
    run = BenchmarkRun(
        created_at=datetime.now(UTC).isoformat(),
        base_url=base_url,
        models=all_models,
        task_ids=all_task_ids,
        trials=list(existing_by_key.values()),
    )

    jobs: list[tuple[str, TaskSpec, int]] = []
    for m in models:
        for t in tasks:
            for ti in range(1, max(1, trials_per_task) + 1):
                if (m, t.id, mode, ti) in existing_by_key:
                    continue
                jobs.append((m, t, ti))

    if not jobs:
        _save_run_atomic(run, out_path)
        return run

    lock = threading.Lock()

    def _worker(model_id: str, spec: TaskSpec, ti: int) -> TrialResult:
        return run_model_task(
            spec,
            model=model_id,
            base_url=base_url,
            api_key=api_key,
            mode=mode,
            trial_index=ti,
            timeout_scale=timeout_scale,
            backend=backend,
            docker_image=docker_image,
            poe2_bin=poe2_bin,
            max_turns=max_turns,
            timeout_sec=timeout_sec,
            request_timeout_sec=request_timeout_sec,
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        fut_map = {pool.submit(_worker, m, t, ti): (m, t, ti) for m, t, ti in jobs}
        for fut in concurrent.futures.as_completed(fut_map):
            res = fut.result()
            with lock:
                existing_by_key[(res.model, res.task_id, res.mode, res.trial_index)] = res
                run.trials = [
                    existing_by_key[k]
                    for k in sorted(
                        existing_by_key.keys(),
                        key=lambda x: (
                            all_models.index(x[0]) if x[0] in all_models else 999,
                            x[2],
                            x[1],
                            x[3],
                        ),
                    )
                ]
                _save_run_atomic(run, out_path)
            if on_trial_done is not None:
                on_trial_done(res)

    return run
