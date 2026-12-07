# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Leaderboard, family comparison, pass^k, conditional accuracy, tool-lift, and heatmap reports."""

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


def _compute_pass_k(trials: list[TrialResult]) -> tuple[int, float]:
    """Return (k, pass^k_pct) where pass^k measures tasks passed on ALL k trials."""
    by_task: dict[str, list[TrialResult]] = defaultdict(list)
    for t in trials:
        by_task[t.task_id].append(t)
    max_k = max((len(v) for v in by_task.values()), default=1)
    if max_k <= 1:
        return 1, 0.0
    multi = [v for v in by_task.values() if len(v) >= max_k]
    if not multi:
        return 1, 0.0
    all_pass = sum(1 for v in multi if all(x.passed for x in v))
    return max_k, (all_pass / len(multi) * 100.0)


def render_leaderboard_markdown(run: BenchmarkRun) -> str:
    """Render a publication-ready Markdown report with timed, conditional, pass^k, and tool-lift tables."""
    modes_present = sorted({tr.mode for tr in run.trials})
    primary_trials = [tr for tr in run.trials if tr.mode == "with-poe2"] or list(run.trials)

    by_model: dict[str, list[TrialResult]] = defaultdict(list)
    for tr in primary_trials:
        by_model[tr.model].append(tr)

    task_ids = run.task_ids or sorted({tr.task_id for tr in primary_trials})
    has_multi_trial = any(_compute_pass_k(trs)[0] > 1 for trs in by_model.values())

    model_rows = []
    for model, trials in by_model.items():
        n = len(trials)
        passed = sum(1 for t in trials if t.passed)
        pass_pct = (passed / n * 100.0) if n else 0.0
        non_timeout = [t for t in trials if not (t.status == "timeout" and not t.passed)]
        cond_pct = (
            (sum(1 for t in non_timeout if t.passed) / len(non_timeout) * 100.0)
            if non_timeout
            else 0.0
        )
        timeouts = sum(1 for t in trials if t.status == "timeout" and not t.passed)
        wrong_ans = sum(1 for t in trials if not t.passed and t.status == "completed")
        partial_pct = _avg([t.partial_score for t in trials]) * 100.0
        avg_turns = _avg([float(t.turns) for t in trials])
        avg_tools = _avg([float(t.tool_calls) for t in trials])
        avg_sec = _avg([t.elapsed_sec for t in trials])
        avg_tool_sec = _avg([t.tool_exec_sec for t in trials])
        tot_tok = sum(t.total_tokens for t in trials)
        k_val, pass_k_pct = _compute_pass_k(trials)
        fail_counts = Counter(
            t.diagnostics.primary_failure
            for t in trials
            if not t.passed and t.diagnostics.primary_failure
        )
        top_fail = fail_counts.most_common(1)[0][0] if fail_counts else "none"
        model_rows.append(
            {
                "model": model,
                "family": trials[0].family if trials else "Other",
                "n": n,
                "passed": passed,
                "pass_pct": pass_pct,
                "cond_pct": cond_pct,
                "wrong_ans": wrong_ans,
                "timeouts": timeouts,
                "k_val": k_val,
                "pass_k_pct": pass_k_pct,
                "partial_pct": partial_pct,
                "avg_turns": avg_turns,
                "avg_tools": avg_tools,
                "avg_sec": avg_sec,
                "avg_tool_sec": avg_tool_sec,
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
        f"- **Models Evaluated:** `{len(model_rows)}` ({len(run.trials)} total trials; modes: `{', '.join(modes_present)}`)",
        "",
        "## 1. Overall Model Leaderboard (`with-poe2`)",
        "",
    ]

    if has_multi_trial:
        lines.extend(
            [
                "| Rank | Model | Family | Pass@1 | Pass^k | Cond. Pass (No-TO) | Wrong | Timeouts | Partial | Avg Turns | Avg Time | Total Tokens | Top Failure |",
                "| ---: | :--- | :--- | :---: | :---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |",
            ]
        )
        for idx, r in enumerate(model_rows, start=1):
            pk_str = f"{r['pass_k_pct']:.1f}% (k={r['k_val']})" if r["k_val"] > 1 else "—"
            lines.append(
                f"| {idx} | `{r['model']}` | {r['family']} | "
                f"**{r['passed']}/{r['n']} ({r['pass_pct']:.1f}%)** | {pk_str} | "
                f"{r['cond_pct']:.1f}% | {r['wrong_ans']} | {r['timeouts']} | {r['partial_pct']:.1f}% | "
                f"{r['avg_turns']:.1f} | {r['avg_sec']:.1f}s | {r['tot_tok']:,} | `{r['top_fail']}` |"
            )
    else:
        lines.extend(
            [
                "| Rank | Model | Family | Pass@1 | Cond. Pass (No-TO) | Wrong | Timeouts | Partial | Avg Turns | Avg Time | Total Tokens | Top Failure |",
                "| ---: | :--- | :--- | :---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |",
            ]
        )
        for idx, r in enumerate(model_rows, start=1):
            lines.append(
                f"| {idx} | `{r['model']}` | {r['family']} | "
                f"**{r['passed']}/{r['n']} ({r['pass_pct']:.1f}%)** | "
                f"{r['cond_pct']:.1f}% | {r['wrong_ans']} | {r['timeouts']} | {r['partial_pct']:.1f}% | "
                f"{r['avg_turns']:.1f} | {r['avg_sec']:.1f}s | "
                f"{r['tot_tok']:,} | `{r['top_fail']}` |"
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
            "| Family | Models | Best Model (Pass@1) | Mean Pass@1 | Mean Cond. Pass | Mean Partial | Mean Time/Task |",
            "| :--- | ---: | :--- | :---: | :---: | :---: | ---: |",
        ]
    )
    for fam, rows in sorted(by_family.items()):
        best = rows[0]
        lines.append(
            f"| **{fam}** | {len(rows)} | `{best['model']}` ({best['pass_pct']:.1f}%) | "
            f"{_avg([r['pass_pct'] for r in rows]):.1f}% | "
            f"{_avg([r['cond_pct'] for r in rows]):.1f}% | "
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
                "| Tier / Line | Models | Best Model | Mean Pass@1 | Mean Cond. Pass | Avg Turns | Avg Time |",
                "| :--- | ---: | :--- | :---: | :---: | ---: | ---: |",
            ]
        )
        sub_order = sorted(
            by_sub.items(),
            key=lambda kv: (
                -_avg([r["pass_pct"] for r in kv[1]]),
                -_avg([r["partial_pct"] for r in kv[1]]),
            ),
        )
        for sub, rows in sub_order:
            best = rows[0]
            lines.append(
                f"| **{sub}** | {len(rows)} | `{best['model']}` ({best['pass_pct']:.1f}%) | "
                f"{_avg([r['pass_pct'] for r in rows]):.1f}% | "
                f"{_avg([r['cond_pct'] for r in rows]):.1f}% | "
                f"{_avg([r['avg_turns'] for r in rows]):.1f} | "
                f"{_avg([r['avg_sec'] for r in rows]):.1f}s |"
            )

    # Tool-Lift Section (when both no-tools and with-poe2 are present)
    no_tools_trials = [tr for tr in run.trials if tr.mode == "no-tools"]
    if no_tools_trials:
        nt_by_model: dict[str, list[TrialResult]] = defaultdict(list)
        for tr in no_tools_trials:
            nt_by_model[tr.model].append(tr)
        lines.extend(
            [
                "",
                "## 3. Tool-Lift Ablation (`no-tools` vs. `with-poe2`)",
                "",
                "| Model | Family | `no-tools` Pass@1 | `no-tools` Partial | `with-poe2` Pass@1 (Same Tasks) | Tool Lift |",
                "| :--- | :--- | :---: | :---: | :---: | :---: |",
            ]
        )
        for m, nt_trs in sorted(nt_by_model.items()):
            nt_tids = {t.task_id for t in nt_trs}
            wp_trs = [t for t in by_model.get(m, []) if t.task_id in nt_tids]
            nt_pass = sum(1 for t in nt_trs if t.passed)
            nt_pct = nt_pass / len(nt_trs) * 100.0
            nt_part = _avg([t.partial_score for t in nt_trs]) * 100.0
            if wp_trs:
                wp_pass = sum(1 for t in wp_trs if t.passed)
                wp_pct = wp_pass / len(wp_trs) * 100.0
                wp_str = f"**{wp_pass}/{len(wp_trs)} ({wp_pct:.1f}%)**"
                lift_str = f"**+{wp_pct - nt_pct:.1f} pp**"
            else:
                wp_str = "—"
                lift_str = "—"
            lines.append(
                f"| `{m}` | {nt_trs[0].family} | {nt_pass}/{len(nt_trs)} ({nt_pct:.1f}%) | "
                f"{nt_part:.1f}% | {wp_str} | {lift_str} |"
            )

    # Task Difficulty & Discrimination Table
    by_task: dict[str, list[TrialResult]] = defaultdict(list)
    for tr in primary_trials:
        by_task[tr.task_id].append(tr)

    sec_num = 4 if no_tools_trials else 3
    lines.extend(
        [
            "",
            f"## {sec_num}. Task Discrimination & Pass Rate",
            "",
            "| Task ID | Pillar | Diff | Trials Passed | Pass Rate | Mean Partial | Common Failure |",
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
            t.diagnostics.primary_failure
            for t in trs
            if not t.passed and t.diagnostics.primary_failure
        )
        common_fail = fails.most_common(1)[0][0] if fails else "none"
        lines.append(
            f"| `{tid}` | {trs[0].pillar} | `{trs[0].difficulty}` | "
            f"{p}/{n} | {p / n * 100:.1f}% | {_avg([t.partial_score for t in trs]) * 100:.1f}% | `{common_fail}` |"
        )

    # Compact Task x Model Matrix (only tasks evaluated in primary mode)
    matrix_task_ids = [tid for tid in task_ids if by_task.get(tid)]
    lines.extend(["", f"## {sec_num + 1}. Task × Model Matrix", ""])
    short_ids = [tid.split("-", 1)[0] if tid[:2].isdigit() else tid[:8] for tid in matrix_task_ids]
    header = "| Model | " + " | ".join(f"`{s}`" for s in short_ids) + " |"
    sep = "| :--- | " + " | ".join(":---:" for _ in short_ids) + " |"
    lines.extend([header, sep])

    lookup: dict[tuple[str, str], list[TrialResult]] = defaultdict(list)
    for tr in primary_trials:
        lookup[(tr.model, tr.task_id)].append(tr)
    for r in model_rows:
        cells = []
        for tid in matrix_task_ids:
            trs = lookup.get((r["model"], tid), [])
            if not trs:
                cells.append("—")
            elif len(trs) == 1:
                tr = trs[0]
                if tr.passed:
                    cells.append("PASS")
                elif tr.status == "api_error":
                    cells.append("ERR")
                elif tr.status == "timeout":
                    cells.append("TO")
                else:
                    cells.append(f"{tr.tests_passed}/{tr.tests_total}")
            else:
                p = sum(1 for x in trs if x.passed)
                cells.append(f"{p}/{len(trs)}")
        lines.append(f"| `{r['model']}` | " + " | ".join(cells) + " |")

    # Failure Taxonomy Breakdown
    fail_all = Counter(
        tr.diagnostics.primary_failure
        for tr in primary_trials
        if not tr.passed and tr.diagnostics.primary_failure
    )
    if fail_all:
        total_fails = sum(fail_all.values())
        lines.extend(
            [
                "",
                f"## {sec_num + 2}. Stuck-Mode & Failure Taxonomy",
                "",
                "| Failure Mode | Count | Share of Failures |",
                "| :--- | ---: | ---: |",
            ]
        )
        for mode, cnt in fail_all.most_common():
            lines.append(f"| `{mode}` | {cnt} | {cnt / total_fails * 100:.1f}% |")

    lines.append("")
    return "\n".join(lines)
