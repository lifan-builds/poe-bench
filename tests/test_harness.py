# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds.
"""Unit tests for the PoE-Bench harness, task registry, sandbox isolation, and reporting."""

from __future__ import annotations

import pytest

from poe_bench.models import BenchmarkRun, StuckDiagnostics, ToolEvent, TrialResult, VerifierResult
from poe_bench.registry import discover_tasks
from poe_bench.report import render_leaderboard_markdown
from poe_bench.runner import classify_model_family, diagnose_trial
from poe_bench.sandbox import TrialSandbox


def test_all_12_tasks_valid_and_offline() -> None:
    tasks = discover_tasks()
    assert len(tasks) == 12
    ids = [t.id for t in tasks]
    assert len(set(ids)) == 12
    for t in tasks:
        assert t.offline is True
        assert t.deliverables, f"{t.id} must declare deliverables"
        assert t.stuck_modes_tested, f"{t.id} must declare stuck_modes_tested"
        instr = t.instruction_path.read_text(encoding="utf-8").strip()
        assert instr
        # Zero-spoiler hygiene: task prompts must not spoon-feed literal `poe2 <subcmd>` recipes or CLI flags.
        assert "poe2 pob " not in instr and "poe2 wiki " not in instr and "poe2 craft " not in instr
        assert "poe2 trade " not in instr and "poe2 filter " not in instr
        assert " --" not in instr, f"{t.id} instruction.md leaks CLI flag spoiler"


def test_sandbox_workspace_confinement() -> None:
    task = discover_tasks(only_ids=["09-filter-doctor-heal"])[0]
    with TrialSandbox(task) as sb:
        assert (sb.workspace_dir / "broken_legacy.filter").is_file()
        assert sb.resolve_workspace_path("broken_legacy.filter").is_file()
        with pytest.raises(PermissionError):
            sb.resolve_workspace_path("../poe2_cache/secret")
        with pytest.raises(PermissionError):
            sb.resolve_workspace_path("/etc/passwd")


def test_model_family_classification() -> None:
    assert classify_model_family("gemini-4-neon-high") == "Gemini"
    assert classify_model_family("gpt-6.2-astra") == "GPT"
    assert classify_model_family("claude-opus-5-5-high") == "Claude"
    assert classify_model_family("oracle") == "Oracle"


def test_stuck_diagnostics_catches_loops_and_missing_files() -> None:
    task = discover_tasks(only_ids=["09-filter-doctor-heal"])[0]
    with TrialSandbox(task) as sb:
        events = [
            ToolEvent(
                turn=1,
                tool="run_command",
                arguments={"command": "poe2 filter heal --bad-flag broken_legacy.filter"},
                exit_code=2,
                output_preview="Error: No such option: --bad-flag",
                is_error=True,
            ),
            ToolEvent(
                turn=2,
                tool="run_command",
                arguments={"command": "poe2 filter heal --bad-flag broken_legacy.filter"},
                exit_code=2,
                output_preview="Error: No such option: --bad-flag",
                is_error=True,
            ),
        ]
        ver = VerifierResult(passed=False, tests_passed=0, tests_total=3, partial_score=0.0, elapsed_sec=0.5)
        diag = diagnose_trial(task, sb, "completed", events, ver)
        assert diag.primary_failure == "missing_deliverable"
        assert "repeated_command_loop" in diag.signals
        assert "cli_flag_confusion" in diag.signals
        assert "healed.filter" in diag.missing_deliverables


def test_render_leaderboard_markdown() -> None:
    run = BenchmarkRun(
        created_at="2026-12-02T00:00:00Z",
        models=["gpt-6.2-astra", "gemini-4-neon-high"],
        task_ids=["01-pob-dewater-audit"],
        trials=[
            TrialResult(
                task_id="01-pob-dewater-audit",
                pillar="Headless PoB2",
                difficulty="medium",
                model="gpt-6.2-astra",
                family="GPT",
                status="completed",
                passed=True,
                tests_passed=5,
                tests_total=5,
                partial_score=1.0,
                turns=4,
                tool_calls=6,
                elapsed_sec=12.5,
                total_tokens=4200,
                diagnostics=StuckDiagnostics(poe2_calls=3),
            ),
            TrialResult(
                task_id="01-pob-dewater-audit",
                pillar="Headless PoB2",
                difficulty="medium",
                model="gemini-4-neon-high",
                family="Gemini",
                status="completed",
                passed=False,
                tests_passed=3,
                tests_total=5,
                partial_score=0.6,
                turns=6,
                tool_calls=9,
                elapsed_sec=18.2,
                total_tokens=5100,
                diagnostics=StuckDiagnostics(primary_failure="domain_logic_error", poe2_calls=2),
            ),
        ],
    )
    md = render_leaderboard_markdown(run)
    assert "Overall Model Leaderboard" in md
    assert "gpt-6.2-astra" in md
    assert "gemini-4-neon-high" in md
    assert "Stuck-Mode & Failure Taxonomy" in md
