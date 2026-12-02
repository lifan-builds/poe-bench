# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds.
"""Leaderboard, family comparison, heatmap, and stuck-mode reporting for PoE-Bench."""

from __future__ import annotations

from collections import Counter, defaultdict

from poe_bench.models import BenchmarkRun, TrialResult


def _avg(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def _subfamily(model: str) -> str:
    low = model.lower()
    for prefix, label in (
        ("gemini-4-neon", "Gemini 4 Neon"),
        ("gemini-4-hydrogen", "Gemini 4 Hydrogen"),
        ("gemini-4-carbon", "Gemini 4 Carbon"),
        ("gpt-6.2", "GPT-6.2"),
        ("gpt-6.1", "GPT-6.1"),
        ("gpt-6-", "GPT-6"),
        ("gpt-5.6", "GPT-5.6"),
        ("claude-opus", "Claude Opus"),
        ("claude-sonnet", "Claude Sonnet"),
    ):
        if low.startswith(prefix):
            return label
    return model


def render_leaderboard_markdown(run: BenchmarkRun) -> str:
    """Render a comprehensive publication-ready Markdown report for a BenchmarkRun."""
    by_model: dict[str, list[TrialResult]] = defaultdict(list)
    for tr in run.trials:
        by_model[tr.model].append(tr)

    task_ids = run.task_ids or sorted({tr.task_id for tr in run.trials})

    # Rank models by Pass Rate desc, Partial Score desc, Avg Elapsed asc
    model_rows = []
    for model, trials in by_model.items():
        n = len(trials)
        passed = sum(1 for t in trials if t.passed)
        pass_pct = (passed / n * 100.0) if n else 0.0
        partial_pct = _avg([t.partial_score for t in trials]) * 100.0
        avg_turns = _avg([float(t.turns) for t in trials])
        avg_tools = _avg([float(t.tool_calls) for t in trials])
        avg_sec = _avg([t.elapsed_sec for t in trials])
        tot_tok = sum(t.total_tokens for t in trials)
        fail_counts = Counter(
            t.diagnostics.primary_failure for t in trials if not t.passed and t.diagnostics.primary_failure
        )
        top_fail = fail_counts.most_common(1)[0][0] if fail_counts else "none"
        model_rows.append(
            {
                "model": model,
                "family": trials[0].family if trials else "Other",
                "n": n,
                "passed": passed,
                "pass_pct": pass_pct,
                "partial_pct": partial_pct,
                "avg_turns": avg_turns,
                "avg_tools": avg_tools,
                "avg_sec": avg_sec,
                "tot_tok": tot_tok,
                "top_fail": top_fail,
            }
        )

    model_rows.sort(key=lambda r: (-r["pass_pct"], -r["partial_pct"], r["avg_sec"]))

    lines: list[str] = [
        f"# {run.benchmark} v{run.version} — Model Benchmark Report (PoE2 Patch `{run.patch}`)",
        "",
        f"- **Generated:** `{run.created_at}`",
        f"- **Tasks:** `{len(task_ids)}` offline-deterministic execution tasks",
        f"- **Models Evaluated:** `{len(model_rows)}` ({len(run.trials)} total trials)",
        "",
        "## 1. Overall Model Leaderboard",
        "",
        "| Rank | Model | Family | Pass@1 | Partial Score | Avg Turns | Avg Calls | Avg Time | Total Tokens | Top Failure Mode |",
        "| ---: | :--- | :--- | :---: | :---: | ---: | ---: | ---: | ---: | :--- |",
    ]
    for idx, r in enumerate(model_rows, start=1):
        lines.append(
            f"| {idx} | `{r['model']}` | {r['family']} | "
            f"**{r['passed']}/{r['n']} ({r['pass_pct']:.1f}%)** | "
            f"{r['partial_pct']:.1f}% | {r['avg_turns']:.1f} | {r['avg_tools']:.1f} | "
            f"{r['avg_sec']:.1f}s | {r['tot_tok']:,} | `{r['top_fail']}` |"
        )

    # Family Summary
    by_family: dict[str, list[dict]] = defaultdict(list)
    for r in model_rows:
        by_family[r["family"]].append(r)

    lines.extend(
        [
            "",
            "## 2. Model Family Comparison",
            "",
            "| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Partial Score | Mean Time/Task |",
            "| :--- | ---: | :--- | :---: | :---: | ---: |",
        ]
    )
    for fam, rows in sorted(by_family.items()):
        best = rows[0]
        lines.append(
            f"| **{fam}** | {len(rows)} | `{best['model']}` ({best['pass_pct']:.1f}%) | "
            f"{_avg([r['pass_pct'] for r in rows]):.1f}% | "
            f"{_avg([r['partial_pct'] for r in rows]):.1f}% | "
            f"{_avg([r['avg_sec'] for r in rows]):.1f}s |"
        )

    # Sub-family / Tier Breakdown
    by_sub: dict[str, list[dict]] = defaultdict(list)
    for r in model_rows:
        by_sub[_subfamily(r["model"])].append(r)

    if len(by_sub) > len(by_family):
        lines.extend(
            [
                "",
                "### Architecture / Tier Breakdown",
                "",
                "| Tier / Line | Models | Best Model | Mean Pass@1 | Mean Partial | Avg Turns | Avg Time |",
                "| :--- | ---: | :--- | :---: | :---: | ---: | ---: |",
            ]
        )
        sub_order = sorted(by_sub.items(), key=lambda kv: (-_avg([r["pass_pct"] for r in kv[1]]), -_avg([r["partial_pct"] for r in kv[1]])))
        for sub, rows in sub_order:
            best = rows[0]
            lines.append(
                f"| **{sub}** | {len(rows)} | `{best['model']}` ({best['pass_pct']:.1f}%) | "
                f"{_avg([r['pass_pct'] for r in rows]):.1f}% | "
                f"{_avg([r['partial_pct'] for r in rows]):.1f}% | "
                f"{_avg([r['avg_turns'] for r in rows]):.1f} | "
                f"{_avg([r['avg_sec'] for r in rows]):.1f}s |"
            )

    # Task Difficulty & Discrimination Table
    by_task: dict[str, list[TrialResult]] = defaultdict(list)
    for tr in run.trials:
        by_task[tr.task_id].append(tr)

    lines.extend(
        [
            "",
            "## 3. Task Discrimination & Pass Rate",
            "",
            "| Task ID | Pillar | Diff | Models Passed | Pass Rate | Mean Partial | Common Failure |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
        ]
    )
    for tid in task_ids:
        trs = by_task.get(tid, [])
        if not trs:
            continue
        p = sum(1 for t in trs if t.passed)
        n = len(trs)
        fails = Counter(
            t.diagnostics.primary_failure for t in trs if not t.passed and t.diagnostics.primary_failure
        )
        common_fail = fails.most_common(1)[0][0] if fails else "none"
        lines.append(
            f"| `{tid}` | {trs[0].pillar} | `{trs[0].difficulty}` | "
            f"{p}/{n} | {p / n * 100:.1f}% | {_avg([t.partial_score for t in trs]) * 100:.1f}% | `{common_fail}` |"
        )

    # Compact Task x Model Matrix
    lines.extend(["", "## 4. Task × Model Matrix", ""])
    short_ids = [tid.split("-", 1)[0] if tid[:2].isdigit() else tid[:8] for tid in task_ids]
    header = "| Model | " + " | ".join(f"`{s}`" for s in short_ids) + " |"
    sep = "| :--- | " + " | ".join(":---:" for _ in short_ids) + " |"
    lines.extend([header, sep])

    lookup = {(tr.model, tr.task_id): tr for tr in run.trials}
    for r in model_rows:
        cells = []
        for tid in task_ids:
            tr = lookup.get((r["model"], tid))
            if tr is None:
                cells.append("—")
            elif tr.passed:
                cells.append("PASS")
            elif tr.status == "api_error":
                cells.append("ERR")
            else:
                cells.append(f"{tr.tests_passed}/{tr.tests_total}")
        lines.append(f"| `{r['model']}` | " + " | ".join(cells) + " |")

    # Failure Taxonomy Breakdown
    fail_all = Counter(
        tr.diagnostics.primary_failure
        for tr in run.trials
        if not tr.passed and tr.diagnostics.primary_failure
    )
    if fail_all:
        total_fails = sum(fail_all.values())
        lines.extend(
            [
                "",
                "## 5. Stuck-Mode & Failure Taxonomy",
                "",
                "| Failure Mode | Count | Share of Failures |",
                "| :--- | ---: | ---: |",
            ]
        )
        for mode, cnt in fail_all.most_common():
            lines.append(f"| `{mode}` | {cnt} | {cnt / total_fails * 100:.1f}% |")

    lines.append("")
    return "\n".join(lines)
