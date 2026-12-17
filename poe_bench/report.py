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


def _failure_counts(trials: list[TrialResult]) -> Counter[str]:
    return Counter(
        t.diagnostics.primary_failure
        for t in trials
        if not t.passed and t.diagnostics.primary_failure
    )


def _compute_pass_k(by_task: dict[str, list[TrialResult]]) -> tuple[int, float]:
    """Count tasks passed on all k trials, considering only tasks with a full set."""
    k = max(map(len, by_task.values()))
    if k == 1:
        return 1, 0.0
    full = [group for group in by_task.values() if len(group) == k]
    all_pass = sum(all(t.passed for t in group) for group in full)
    return k, all_pass / len(full) * 100.0


class _ModelStats:
    def __init__(self, trials: list[TrialResult]) -> None:
        self.model = trials[0].model
        self.family = trials[0].family
        self.by_task: dict[str, list[TrialResult]] = defaultdict(list)
        self.n = len(trials)
        self.passed = self.timeouts = self.wrong_ans = self.tot_tok = 0
        for t in trials:
            self.by_task[t.task_id].append(t)
            self.tot_tok += t.total_tokens
            if t.passed:
                self.passed += 1
            elif t.status == "timeout":
                self.timeouts += 1
            elif t.status == "completed":
                self.wrong_ans += 1

        finished = self.n - self.timeouts
        self.pass_pct = self.passed / self.n * 100.0
        self.cond_pct = self.passed / finished * 100.0 if finished else 0.0
        self.k_val, self.pass_k_pct = _compute_pass_k(self.by_task)
        self.partial_pct = _avg([t.partial_score for t in trials]) * 100.0
        self.avg_turns = _avg([float(t.turns) for t in trials])
        self.avg_sec = _avg([t.elapsed_sec for t in trials])
        failures = _failure_counts(trials)
        self.top_fail = failures.most_common(1)[0][0] if failures else "none"


def render_leaderboard_markdown(run: BenchmarkRun) -> str:
    """Render a publication-ready Markdown report with timed, conditional, pass^k, and tool-lift tables."""
    modes_present = sorted({tr.mode for tr in run.trials})
    primary_trials = [tr for tr in run.trials if tr.mode == "with-poe2"] or run.trials
    by_model: dict[str, list[TrialResult]] = defaultdict(list)
    by_task: dict[str, list[TrialResult]] = defaultdict(list)
    for tr in primary_trials:
        by_model[tr.model].append(tr)
        by_task[tr.task_id].append(tr)

    task_ids = run.task_ids or sorted(by_task)
    model_rows = [_ModelStats(trials) for trials in by_model.values()]
    model_rows.sort(key=lambda r: (-r.pass_pct, -r.partial_pct, r.avg_sec))
    has_multi_trial = any(r.k_val > 1 for r in model_rows)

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

    pass_k_header = " Pass^k |" if has_multi_trial else ""
    pass_k_sep = " :---: |" if has_multi_trial else ""
    lines.extend(
        [
            f"| Rank | Model | Family | Pass@1 |{pass_k_header} Cond. Pass (No-TO) | Wrong | Timeouts | Partial | Avg Turns | Avg Time | Total Tokens | Top Failure |",
            f"| ---: | :--- | :--- | :---: |{pass_k_sep} :---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |",
        ]
    )
    by_family: dict[str, list[_ModelStats]] = defaultdict(list)
    by_sub: dict[str, list[_ModelStats]] = defaultdict(list)
    for idx, r in enumerate(model_rows, start=1):
        by_family[r.family].append(r)
        by_sub[_subfamily(r.model)].append(r)
        pass_k_cell = ""
        if has_multi_trial:
            pass_k_cell = f" {r.pass_k_pct:.1f}% (k={r.k_val}) |" if r.k_val > 1 else " — |"
        lines.append(
            f"| {idx} | `{r.model}` | {r.family} | "
            f"**{r.passed}/{r.n} ({r.pass_pct:.1f}%)** |{pass_k_cell} "
            f"{r.cond_pct:.1f}% | {r.wrong_ans} | {r.timeouts} | {r.partial_pct:.1f}% | "
            f"{r.avg_turns:.1f} | {r.avg_sec:.1f}s | {r.tot_tok:,} | `{r.top_fail}` |"
        )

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
            f"| **{fam}** | {len(rows)} | `{best.model}` ({best.pass_pct:.1f}%) | "
            f"{_avg([r.pass_pct for r in rows]):.1f}% | "
            f"{_avg([r.cond_pct for r in rows]):.1f}% | "
            f"{_avg([r.partial_pct for r in rows]):.1f}% | "
            f"{_avg([r.avg_sec for r in rows]):.1f}s |"
        )

    # Sub-family / Tier Breakdown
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
                -_avg([r.pass_pct for r in kv[1]]),
                -_avg([r.partial_pct for r in kv[1]]),
            ),
        )
        for sub, rows in sub_order:
            best = rows[0]
            lines.append(
                f"| **{sub}** | {len(rows)} | `{best.model}` ({best.pass_pct:.1f}%) | "
                f"{_avg([r.pass_pct for r in rows]):.1f}% | "
                f"{_avg([r.cond_pct for r in rows]):.1f}% | "
                f"{_avg([r.avg_turns for r in rows]):.1f} | "
                f"{_avg([r.avg_sec for r in rows]):.1f}s |"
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
        fails = _failure_counts(trs)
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

    for r in model_rows:
        cells = []
        for tid in matrix_task_ids:
            cell_trials = r.by_task.get(tid)
            if not cell_trials:
                cells.append("—")
            elif len(cell_trials) == 1:
                tr = cell_trials[0]
                if tr.passed:
                    cells.append("PASS")
                elif tr.status == "api_error":
                    cells.append("ERR")
                elif tr.status == "timeout":
                    cells.append("TO")
                else:
                    cells.append(f"{tr.tests_passed}/{tr.tests_total}")
            else:
                p = sum(1 for x in cell_trials if x.passed)
                cells.append(f"{p}/{len(cell_trials)}")
        lines.append(f"| `{r.model}` | " + " | ".join(cells) + " |")

    # Failure Taxonomy Breakdown
    fail_all = _failure_counts(primary_trials)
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
