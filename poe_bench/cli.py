# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""CLI entrypoint for PoE-Bench (`poe-bench`)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import typer

from poe_bench import __version__

app = typer.Typer(
    name="poe-bench",
    help="Terminal-Bench-style agentic execution benchmark for Path of Exile 2 (PoE2).",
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
    from poe_bench.registry import discover_tasks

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
        os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "--base-url",
        help="OpenAI-compatible API base URL (env: OPENAI_BASE_URL).",
    ),
    api_key: str = typer.Option(
        os.environ.get("OPENAI_API_KEY", ""),
        "--api-key",
        help="Bearer API key (env: OPENAI_API_KEY).",
    ),
    family: str | None = typer.Option(None, "--family", help="Filter prefix (e.g. gemini, gpt, claude)."),
) -> None:
    """List callable models from the configured OpenAI-compatible endpoint."""
    import httpx

    if not api_key:
        raise typer.BadParameter("Missing API key: pass --api-key or set OPENAI_API_KEY.")
    resp = httpx.get(
        base_url.rstrip("/") + "/models",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=15.0,
    )
    resp.raise_for_status()
    ids = [m["id"] for m in resp.json().get("data", [])]
    if family:
        prefixes = tuple(p.strip().lower() for p in family.split(",") if p.strip())
        ids = [m for m in ids if m.lower().startswith(prefixes)]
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

    from poe_bench.registry import discover_tasks
    from poe_bench.runner import run_oracle_task

    tasks = discover_tasks(tasks_dir, only_ids=task)
    passed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futs = [pool.submit(run_oracle_task, spec, poe2_bin) for spec in tasks]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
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
        os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "--base-url",
        help="OpenAI-compatible base URL (env: OPENAI_BASE_URL).",
    ),
    api_key: str = typer.Option(
        os.environ.get("OPENAI_API_KEY", ""),
        "--api-key",
        help="Bearer API key (env: OPENAI_API_KEY).",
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
    from poe_bench.registry import discover_tasks
    from poe_bench.report import render_leaderboard_markdown
    from poe_bench.runner import execute_benchmark_matrix

    if not api_key:
        raise typer.BadParameter("Missing API key: pass --api-key or set OPENAI_API_KEY.")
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
    from poe_bench.models import BenchmarkRun
    from poe_bench.report import render_leaderboard_markdown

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

    from poe_bench.models import BenchmarkRun
    from poe_bench.report import render_leaderboard_markdown

    merged_trials = {}
    model_order: dict[str, int] = {}
    all_tasks: set[str] = set()
    base_url = ""
    for rf in run_files:
        run = BenchmarkRun.model_validate_json(rf.read_text(encoding="utf-8"))
        base_url = base_url or run.base_url
        for model in run.models:
            model_order.setdefault(model, len(model_order))
        all_tasks.update(run.task_ids)
        for tr in run.trials:
            merged_trials[(tr.model, tr.task_id, tr.mode, tr.trial_index)] = tr
            model_order.setdefault(tr.model, len(model_order))
            all_tasks.add(tr.task_id)

    combined = BenchmarkRun(
        created_at=datetime.now(UTC).isoformat(),
        base_url=base_url,
        models=list(model_order),
        task_ids=sorted(all_tasks),
        trials=sorted(
            merged_trials.values(),
            key=lambda t: (model_order[t.model], t.mode, t.task_id, t.trial_index),
        ),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(combined.model_dump_json(indent=2), encoding="utf-8")
    typer.echo(f"Merged {len(combined.trials)} trials across {len(model_order)} models -> {out}")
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
    from poe_bench.models import BenchmarkRun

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


@app.command("scrub")
def cmd_scrub(
    run_file: Path = typer.Argument(..., help="Input BenchmarkRun JSON file."),
    out: Path = typer.Option(..., "--out", "-o", help="Output scrubbed JSON or .json.gz path."),
    drop_events: bool = typer.Option(
        False,
        "--drop-events",
        help="Strip per-turn tool events for lightweight Git-friendly summary JSON.",
    ),
    gzip_output: bool = typer.Option(False, "--gzip", help="Write gzip-compressed .json.gz output."),
) -> None:
    """Redact local paths and loopback base URLs from a saved run JSON for public release."""
    from poe_bench.export import scrub_run, write_run_file
    from poe_bench.models import BenchmarkRun

    run = BenchmarkRun.model_validate_json(run_file.read_text(encoding="utf-8"))
    cleaned = scrub_run(run, drop_events=drop_events)
    written = write_run_file(cleaned, out, gzip_output=gzip_output)
    typer.echo(f"Scrubbed {len(cleaned.trials)} trials -> {written}")


@app.command("export")
def cmd_export(
    fmt: str = typer.Option(..., "--format", "-f", help="Export format: 'harbor' or 'hf'."),
    out: Path = typer.Option(..., "--out", "-o", help="Destination directory."),
    results_dir: Path = typer.Option(Path("results"), "--results-dir", help="Directory with saved BenchmarkRun JSONs."),
    docker_image: str = typer.Option(
        "ghcr.io/lifan-builds/poe-bench:latest",
        "--docker-image",
        help="Container image for Harbor export.",
    ),
    tasks_dir: Path | None = typer.Option(None, "--tasks-dir"),
) -> None:
    """Export PoE-Bench tasks and results for Harbor (Terminal-Bench) or Hugging Face Datasets."""
    from poe_bench.export import export_harbor_tasks, export_hf_dataset
    from poe_bench.models import BenchmarkRun
    from poe_bench.registry import discover_tasks

    tasks = discover_tasks(tasks_dir)
    if fmt == "harbor":
        dest = export_harbor_tasks(tasks, out, docker_image=docker_image)
        typer.echo(f"Exported {len(tasks)} Harbor tasks -> {dest}")
        return
    if fmt == "hf":
        runs: dict[str, BenchmarkRun] = {}
        if results_dir.is_dir():
            for jf in sorted(results_dir.glob("poe_bench_*.json")):
                runs[jf.stem] = BenchmarkRun.model_validate_json(jf.read_text(encoding="utf-8"))
        dest = export_hf_dataset(tasks, runs, out)
        typer.echo(f"Exported {len(tasks)} tasks and {len(runs)} result splits to HF dataset -> {dest}")
        return
    raise typer.BadParameter("--format must be 'harbor' or 'hf'")


if __name__ == "__main__":
    app()
