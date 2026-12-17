# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Sanitization (`scrub`) and external ecosystem exporters (`harbor`, `hf`) for PoE-Bench."""

from __future__ import annotations

import gzip
import json
import re
import shutil
from pathlib import Path
from typing import Any

from poe_bench.models import BenchmarkRun, TaskSpec

_LOCAL_TEMP_RE = re.compile(
    r"/(?:private/)?(?:var/folders/[^/\s]+/[^/\s]+/T|tmp)/poebench_[^/\s'\"]+/workspace"
)
_LOCAL_HOME_RE = re.compile(r"/(?:Users|home)/[^/\s'\"]+")


def _scrub_text(text: str) -> str:
    if "/" not in text:
        return text
    out = _LOCAL_TEMP_RE.sub("/workspace", text)
    return _LOCAL_HOME_RE.sub("/home/user", out)


def scrub_run(run: BenchmarkRun, *, drop_events: bool = False) -> BenchmarkRun:
    """Return a public-safe copy of `BenchmarkRun` with local paths and loopback URLs redacted."""
    data = run.model_dump(mode="json")
    base = str(data.get("base_url") or "")
    if any(tok in base for tok in ("127.0.0.1", "localhost", "0.0.0.0")):
        data["base_url"] = ""

    for tr in data.get("trials", []):
        tr["error"] = _scrub_text(str(tr.get("error") or ""))
        tr["final_message"] = _scrub_text(str(tr.get("final_message") or ""))
        ver = tr.get("verifier")
        if isinstance(ver, dict):
            ver["stdout_tail"] = _scrub_text(str(ver.get("stdout_tail") or ""))
            ver["stderr_tail"] = _scrub_text(str(ver.get("stderr_tail") or ""))
            for chk in ver.get("checks", []):
                chk["message"] = _scrub_text(str(chk.get("message") or ""))
        if drop_events:
            tr["events"] = []
        else:
            for ev in tr.get("events", []):
                ev["output_preview"] = _scrub_text(str(ev.get("output_preview") or ""))
                args = ev.get("arguments")
                if isinstance(args, dict):
                    for k, v in args.items():
                        if isinstance(v, str):
                            args[k] = _scrub_text(v)

    return BenchmarkRun.model_validate(data)


def write_run_file(run: BenchmarkRun, out_path: Path, *, gzip_output: bool = False) -> Path:
    """Persist a `BenchmarkRun` as plain JSON or `.json.gz`."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = run.model_dump_json(indent=2)
    if gzip_output or out_path.suffix == ".gz":
        with gzip.open(out_path, "wt", encoding="utf-8") as fh:
            fh.write(payload)
    else:
        out_path.write_text(payload, encoding="utf-8")
    return out_path


def export_harbor_tasks(
    tasks: list[TaskSpec],
    out_dir: Path,
    *,
    docker_image: str = "ghcr.io/lifan-builds/poe-bench:latest",
) -> Path:
    """Export PoE-Bench tasks in Terminal-Bench / Harbor directory layout."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for task in tasks:
        tdir = out_dir / task.id
        if tdir.exists():
            shutil.rmtree(tdir)
        (tdir / "environment").mkdir(parents=True, exist_ok=True)
        (tdir / "tests").mkdir(parents=True, exist_ok=True)
        (tdir / "solution").mkdir(parents=True, exist_ok=True)

        shutil.copy2(task.instruction_path, tdir / "instruction.md")
        shutil.copytree(task.workspace_dir, tdir / "environment" / "workspace")
        shutil.copy2(task.tests_path, tdir / "tests" / "test_outputs.py")
        shutil.copy2(task.solution_path, tdir / "solution" / "solve.sh")

        (tdir / "environment" / "Dockerfile").write_text(
            f"FROM {docker_image}\nCOPY workspace/ /workspace/\nWORKDIR /workspace\n",
            encoding="utf-8",
        )
        (tdir / "tests" / "test.sh").write_text(
            "#!/usr/bin/env bash\nset -euo pipefail\n"
            'POE_BENCH_WORKSPACE=/workspace pytest -q /tests/test_outputs.py\n',
            encoding="utf-8",
        )
        tags = {*task.tags, "poe2", *task.stuck_modes_tested}
        if task.patch and task.patch != "latest":
            tags.add(f"patch-{task.patch}")
        toml_lines = [
            'version = "1.0"',
            "",
            "[metadata]",
            f'id = "{task.id}"',
            f'title = "{task.title.replace(chr(34), chr(39))}"',
            f'author = "{task.author}"',
            f'difficulty = "{task.difficulty}"',
            f'category = "{task.pillar}"',
            f"tags = {json.dumps(sorted(tags))}",
            "",
            "[verifier]",
            f"timeout_sec = {float(task.timeout_sec)}",
            "",
            "[agent]",
            f"timeout_sec = {float(task.timeout_sec)}",
            f"max_turns = {int(task.max_turns)}",
            "",
            "[environment]",
            f'docker_image = "{docker_image}"',
            "allow_internet = false",
        ]
        (tdir / "task.toml").write_text("\n".join(toml_lines) + "\n", encoding="utf-8")

    return out_dir


def export_hf_dataset(
    tasks: list[TaskSpec],
    runs: dict[str, BenchmarkRun],
    out_dir: Path,
) -> Path:
    """Export tasks + scrubbed benchmark runs as a Hugging Face Dataset folder."""
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir = out_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    task_rows: list[dict[str, Any]] = []
    for t in tasks:
        task_rows.append(
            {
                "task_id": t.id,
                "title": t.title,
                "pillar": t.pillar,
                "difficulty": t.difficulty,
                "patch": t.patch,
                "offline": t.offline,
                "timeout_sec": t.timeout_sec,
                "max_turns": t.max_turns,
                "deliverables": t.deliverables,
                "stuck_modes_tested": t.stuck_modes_tested,
                "instruction": t.instruction_path.read_text(encoding="utf-8").strip(),
                "workspace_files": sorted(
                    str(p.relative_to(t.workspace_dir))
                    for p in t.workspace_dir.rglob("*")
                    if p.is_file()
                ),
            }
        )
    (data_dir / "tasks.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in task_rows) + "\n",
        encoding="utf-8",
    )

    split_summaries: list[str] = []
    for split_name, run in sorted(runs.items()):
        # This allowlist omits every field scrub_run redacts (URLs, free text and events).
        rows = [
            {
                "split": split_name,
                "version": run.version,
                "task_id": tr.task_id,
                "pillar": tr.pillar,
                "difficulty": tr.difficulty,
                "model": tr.model,
                "family": tr.family,
                "mode": tr.mode,
                "trial_index": tr.trial_index,
                "timeout_scale": tr.timeout_scale,
                "status": tr.status,
                "passed": tr.passed,
                "tests_passed": tr.tests_passed,
                "tests_total": tr.tests_total,
                "partial_score": tr.partial_score,
                "turns": tr.turns,
                "tool_calls": tr.tool_calls,
                "elapsed_sec": tr.elapsed_sec,
                "llm_wait_sec": tr.llm_wait_sec,
                "tool_exec_sec": tr.tool_exec_sec,
                "prompt_tokens": tr.prompt_tokens,
                "completion_tokens": tr.completion_tokens,
                "total_tokens": tr.total_tokens,
                "primary_failure": tr.diagnostics.primary_failure,
                "signals": tr.diagnostics.signals,
            }
            for tr in run.trials
        ]
        (data_dir / f"{split_name}.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
        split_summaries.append(f"- `data/{split_name}.jsonl`: `{len(rows)}` scrubbed trials")

    card = f"""---
license: gpl-3.0
language:
- en
- zh
pretty_name: PoE-Bench (Path of Exile 2 Agent Execution Benchmark)
tags:
- agent-benchmark
- terminal-bench
- tool-use
- path-of-exile-2
- code-execution
size_categories:
- n<1K
---

# PoE-Bench Dataset (`lifan-builds/poe-bench`)

Offline-deterministic, engine-verified agent execution benchmark for **Path of Exile 2 (PoE2)**.

- **Repository:** https://github.com/lifan-builds/poe-bench
- **Engine:** https://github.com/lifan-builds/poe2brain
- **Live Leaderboard:** https://poe2brain.clifan.com/bench/

## Files

- `data/tasks.jsonl`: `{len(task_rows)}` offline task specifications and zero-spoiler prompts
{chr(10).join(split_summaries)}
"""
    (out_dir / "README.md").write_text(card, encoding="utf-8")
    return out_dir
