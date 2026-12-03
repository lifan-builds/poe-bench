# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds.
"""CLI entrypoint for PoE-Bench (`poe-bench`)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import httpx
import typer

from poe_bench import __version__
from poe_bench.models import BenchmarkRun
from poe_bench.registry import discover_tasks
from poe_bench.report import render_leaderboard_markdown
from poe_bench.runner import execute_benchmark_matrix, run_oracle_task

app = typer.Typer(
    name="poe-bench",
    help="Terminal-Bench-style agentic execution benchmark for Path of Exile 2 (Patch 0.5.5).",
    no_args_is_help=True,
)


@app.command("version")
def cmd_version() -> None:
    """Print PoE-Bench version."""
    typer.echo(f"poe-bench {__version__}")


@app.command("list")
def cmd_list(
    tasks_dir: Path | None = typer.Option(None, "--tasks-dir", help="Custom tasks directory."),
    json_out: bool = typer.Option(False, "--json", help="Emit machine-readable JSON."),
) -> None:
    """List all registered benchmark tasks."""
    tasks = discover_tasks(tasks_dir)
    if json_out:
        typer.echo(
            json.dumps(
                [t.model_dump() for t in tasks],
                indent=2,
                ensure_ascii=False,
            )
        )
        return
    for t in tasks:
        typer.echo(
            f"{t.id:34s}  [{t.difficulty:6s}]  {t.pillar:20s}  {t.title}"
        )
    typer.echo(f"\nTotal: {len(tasks)} tasks")


@app.command("models")
def cmd_models(
    base_url: str = typer.Option(
        os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:18455/v1"),
        "--base-url",
        help="OpenAI-compatible API base URL.",
    ),
    api_key: str = typer.Option(
        os.environ.get("OPENAI_API_KEY", "quotaswitch-local"),
        "--api-key",
        help="Bearer API key.",
    ),
    family: str | None = typer.Option(None, "--family", help="Filter prefix (e.g. gemini, gpt)."),
) -> None:
    """List callable models from the configured OpenAI-compatible endpoint."""
    resp = httpx.get(
        base_url.rstrip("/") + "/models",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=15.0,
    )
    resp.raise_for_status()
    ids = [m["id"] for m in resp.json().get("data", [])]
    if family:
        prefixes = [p.strip().lower() for p in family.split(",") if p.strip()]
        ids = [m for m in ids if any(m.lower().startswith(p) for p in prefixes)]
    for m in ids:
        typer.echo(m)


@app.command("oracle")
def cmd_oracle(
    task: list[str] | None = typer.Option(None, "--task", "-t", help="Specific task ID(s) to verify."),
    workers: int = typer.Option(4, "--workers", "-w", help="Parallel oracle workers."),
    tasks_dir: Path | None = typer.Option(None, "--tasks-dir"),
    poe2_bin: Path | None = typer.Option(None, "--poe2-bin"),
) -> None:
    """Run every task's reference solution/solve.sh and verify 100% pass rate."""
    import concurrent.futures

    tasks = discover_tasks(tasks_dir, only_ids=task)
    passed = 0
    results_by_id = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futs = {pool.submit(run_oracle_task, spec, poe2_bin): spec for spec in tasks}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results_by_id[res.task_id] = res
            tag = "PASS" if res.passed else "FAIL"
            typer.echo(
                f"[{tag}] {res.task_id:34s} {res.tests_passed:2d}/{res.tests_total:2d}  ({res.elapsed_sec:5.1f}s)"
            )
            sys.stdout.flush()
            if not res.passed:
                if res.error:
                    typer.echo(f"       error: {res.error}")
                if res.verifier:
                    for chk in res.verifier.checks:
                        if chk.outcome != "passed":
                            typer.echo(f"       FAIL {chk.name}: {chk.message}")
            else:
                passed += 1
    typer.echo(f"\nOracle summary: {passed}/{len(tasks)} passed")
    if passed != len(tasks):
        raise typer.Exit(code=1)


@app.command("run")
def cmd_run(
    model: list[str] = typer.Option(..., "--model", "-m", help="Model ID(s) to evaluate (repeatable)."),
    task: list[str] | None = typer.Option(None, "--task", "-t", help="Specific task ID(s) to run."),
    mode: str = typer.Option("with-poe2", "--mode", help="Evaluation mode: with-poe2 or no-tools."),
    trials: int = typer.Option(1, "--trials", "-k", help="Number of trials per (model, task) for pass^k."),
    timeout_scale: float = typer.Option(1.0, "--timeout-scale", help="Multiply per-task timeout (e.g. 2.0 for generous track)."),
    backend: str = typer.Option("local", "--backend", help="Sandbox backend: local or docker."),
    docker_image: str = typer.Option("poe-bench:latest", "--docker-image", help="Docker image for --backend docker."),
    out: Path = typer.Option(Path("results/run.json"), "--out", "-o", help="Output JSON run file."),
    report_out: Path | None = typer.Option(None, "--report", help="Optional Markdown leaderboard output path."),
    base_url: str = typer.Option(
        os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:18455/v1"),
        "--base-url",
        help="OpenAI-compatible base URL.",
    ),
    api_key: str = typer.Option(
        os.environ.get("OPENAI_API_KEY", "quotaswitch-local"),
        "--api-key",
        help="Bearer API key.",
    ),
    workers: int = typer.Option(3, "--workers", "-w", help="Parallel trial workers."),
    resume: bool = typer.Option(True, "--resume/--no-resume", help="Reuse completed trials in --out."),
    retry_errors: bool = typer.Option(True, "--retry-errors/--no-retry-errors"),
    max_turns: int | None = typer.Option(None, "--max-turns", help="Override per-task max turns."),
    timeout_sec: int | None = typer.Option(None, "--timeout", help="Override per-task wall timeout."),
    request_timeout: float = typer.Option(150.0, "--request-timeout", help="Per-LLM-call HTTP timeout (s)."),
    tasks_dir: Path | None = typer.Option(None, "--tasks-dir"),
    poe2_bin: Path | None = typer.Option(None, "--poe2-bin"),
) -> None:
    """Run PoE-Bench across one or more models and emit results + leaderboard."""
    if mode not in ("with-poe2", "no-tools"):
        raise typer.BadParameter("--mode must be 'with-poe2' or 'no-tools'")
    if backend not in ("local", "docker"):
        raise typer.BadParameter("--backend must be 'local' or 'docker'")
    tasks = discover_tasks(tasks_dir, only_ids=task)
    typer.echo(
        f"Running PoE-Bench: {len(model)} model(s) × {len(tasks)} task(s) × {trials} trial(s) "
        f"[mode={mode}, timeout_scale={timeout_scale}x, backend={backend}, workers={workers}]"
    )
    sys.stdout.flush()

    def _on_done(res) -> None:
        tag = "PASS" if res.passed else res.diagnostics.primary_failure or "FAIL"
        typer.echo(
            f"  [{tag:22s}] {res.model:24s} | {res.task_id:32s} | "
            f"{res.tests_passed:2d}/{res.tests_total:2d} | {res.turns:2d}t/{res.tool_calls:2d}c | {res.elapsed_sec:5.1f}s"
        )
        sys.stdout.flush()

    run = execute_benchmark_matrix(
        tasks,
        model,
        base_url=base_url,
        api_key=api_key,
        out_path=out,
        mode=mode,  # type: ignore[arg-type]
        trials_per_task=trials,
        timeout_scale=timeout_scale,
        backend=backend,  # type: ignore[arg-type]
        docker_image=docker_image,
        poe2_bin=poe2_bin,
        workers=workers,
        resume=resume,
        retry_errors=retry_errors,
        max_turns=max_turns,
        timeout_sec=timeout_sec,
        request_timeout_sec=request_timeout,
        on_trial_done=_on_done,
    )
    md = render_leaderboard_markdown(run)
    if report_out:
        report_out.parent.mkdir(parents=True, exist_ok=True)
        report_out.write_text(md, encoding="utf-8")
        typer.echo(f"Wrote Markdown report to {report_out}")
    else:
        typer.echo("\n" + md)


@app.command("report")
def cmd_report(
    run_file: Path = typer.Argument(..., help="Saved BenchmarkRun JSON file."),
    out: Path | None = typer.Option(None, "--out", "-o", help="Write Markdown report to file."),
) -> None:
    """Render Markdown leaderboard and failure diagnostics from a saved run JSON."""
    run = BenchmarkRun.model_validate_json(run_file.read_text(encoding="utf-8"))
    md = render_leaderboard_markdown(run)
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        typer.echo(f"Wrote report to {out}")
    else:
        typer.echo(md)


@app.command("merge")
def cmd_merge(
    run_files: list[Path] = typer.Argument(..., help="Two or more BenchmarkRun JSON files to merge."),
    out: Path = typer.Option(Path("results/merged.json"), "--out", "-o", help="Merged JSON output path."),
    report_out: Path | None = typer.Option(None, "--report", help="Optional Markdown leaderboard output path."),
) -> None:
    """Merge multiple BenchmarkRun JSON files (e.g. separate GPT and Gemini family sweeps)."""
    from datetime import UTC, datetime

    merged_trials = {}
    all_models: list[str] = []
    all_tasks: list[str] = []
    base_url = ""
    for rf in run_files:
        run = BenchmarkRun.model_validate_json(rf.read_text(encoding="utf-8"))
        base_url = base_url or run.base_url
        for m in run.models:
            if m not in all_models:
                all_models.append(m)
        for tid in run.task_ids:
            if tid not in all_tasks:
                all_tasks.append(tid)
        for tr in run.trials:
            merged_trials[(tr.model, tr.task_id, tr.mode, tr.trial_index)] = tr
            if tr.model not in all_models:
                all_models.append(tr.model)
            if tr.task_id not in all_tasks:
                all_tasks.append(tr.task_id)

    combined = BenchmarkRun(
        created_at=datetime.now(UTC).isoformat(),
        base_url=base_url,
        models=all_models,
        task_ids=sorted(all_tasks),
        trials=[
            merged_trials[k]
            for k in sorted(
                merged_trials.keys(),
                key=lambda x: (all_models.index(x[0]), x[2], x[1], x[3]),
            )
        ],
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(combined.model_dump_json(indent=2), encoding="utf-8")
    typer.echo(f"Merged {len(combined.trials)} trials across {len(all_models)} models -> {out}")
    if report_out:
        md = render_leaderboard_markdown(combined)
        report_out.parent.mkdir(parents=True, exist_ok=True)
        report_out.write_text(md, encoding="utf-8")
        typer.echo(f"Wrote Markdown report -> {report_out}")


@app.command("inspect")
def cmd_inspect(
    run_file: Path = typer.Argument(..., help="Saved BenchmarkRun JSON file."),
    model: str | None = typer.Option(None, "--model", "-m", help="Filter by model ID."),
    task: str | None = typer.Option(None, "--task", "-t", help="Filter by task ID."),
    failures_only: bool = typer.Option(True, "--failures-only/--all", help="Show failing trials only."),
    limit: int = typer.Option(25, "--limit", "-n", help="Max trials to print."),
) -> None:
    """Inspect failing trajectories, stuck signals, and verifier assertion errors."""
    run = BenchmarkRun.model_validate_json(run_file.read_text(encoding="utf-8"))
    shown = 0
    for tr in run.trials:
        if failures_only and tr.passed:
            continue
        if model and tr.model != model:
            continue
        if task and tr.task_id != task:
            continue
        shown += 1
        typer.echo(
            f"=== {tr.model} | {tr.task_id} | passed={tr.passed} ({tr.tests_passed}/{tr.tests_total}) "
            f"| fail={tr.diagnostics.primary_failure} | signals={tr.diagnostics.signals} "
            f"| turns={tr.turns} calls={tr.tool_calls} errs={tr.diagnostics.command_errors} {tr.elapsed_sec}s ==="
        )
        if tr.error:
            typer.echo(f"  error: {tr.error}")
        if tr.verifier:
            for chk in tr.verifier.checks:
                if chk.outcome != "passed":
                    typer.echo(f"  FAIL {chk.name}: {chk.message[:260]}")
        if shown >= limit:
            break
    if shown == 0:
        typer.echo("No matching trials found.")


if __name__ == "__main__":
    app()
