# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Unit tests for the PoE-Bench harness, task registry, sandbox isolation, scrubbing, and exporters."""

from __future__ import annotations

import json
import stat
from pathlib import Path

import pytest

from poe_bench.export import export_harbor_tasks, export_hf_dataset, scrub_run
from poe_bench.models import (
    BenchmarkRun,
    StuckDiagnostics,
    TaskSpec,
    ToolEvent,
    TrialResult,
    VerifierCheck,
    VerifierResult,
)
from poe_bench.registry import discover_tasks
from poe_bench.report import render_leaderboard_markdown
from poe_bench.runner import classify_model_family, diagnose_trial
from poe_bench.sandbox import TrialSandbox


@pytest.fixture(scope="module")
def filter_task() -> TaskSpec:
    return discover_tasks(only_ids=["09-filter-doctor-heal"])[0]


@pytest.fixture()
def fake_poe2(tmp_path: Path) -> Path:
    bin_path = tmp_path / "poe2"
    bin_path.write_text("#!/usr/bin/env bash\necho 'poe2 mock'\n", encoding="utf-8")
    bin_path.chmod(bin_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return bin_path


def test_all_22_tasks_valid_and_offline() -> None:
    tasks = discover_tasks()
    assert len(tasks) == 22
    ids = [t.id for t in tasks]
    assert len(set(ids)) == 22
    for t in tasks:
        assert t.offline is True
        assert t.deliverables, f"{t.id} must declare deliverables"
        assert t.stuck_modes_tested, f"{t.id} must declare stuck_modes_tested"
        instr = t.instruction_path.read_text(encoding="utf-8").strip()
        assert instr
        # Zero-spoiler hygiene: task prompts must not spoon-feed literal `poe2 <subcmd>` recipes or CLI flags.
        assert "poe2 pob " not in instr and "poe2 wiki " not in instr and "poe2 craft " not in instr
        assert "poe2 trade " not in instr and "poe2 filter " not in instr
        assert "poe2 econ " not in instr and "poe2 ninja " not in instr
        assert " --" not in instr, f"{t.id} instruction.md leaks CLI flag spoiler"


def test_sandbox_workspace_confinement_and_isolation_guards(fake_poe2: Path, filter_task: TaskSpec) -> None:
    with TrialSandbox(filter_task, poe2_bin=fake_poe2, strict_isolation=True) as sb:
        assert (sb.workspace_dir / "broken_legacy.filter").is_file()
        assert sb.resolve_workspace_path("broken_legacy.filter").is_file()
        with pytest.raises(PermissionError):
            sb.resolve_workspace_path("../poe2_cache/secret")
        with pytest.raises(PermissionError):
            sb.resolve_workspace_path("/etc/passwd")

        # Strict isolation blocks host-source peeking into poe2brain or poe-bench tests/solution.
        code, _out, err = sb.run_shell("which poe2")
        assert code == 126 and "isolation policy" in err

        code, _out, err = sb.run_shell("cat /opt/poe2brain/src/poe2brain/__init__.py")
        assert code == 126 and "isolation policy" in err

        code, _out, err = sb.run_shell("python3 -c 'import poe2brain'")
        assert code == 126 and "isolation policy" in err

        env = sb.build_env()
        assert env["POE2BRAIN_NO_UPDATE_CHECK"] == "1"
        assert env["POE2BRAIN_NO_AUTO_UPDATE"] == "1"
        assert Path(env["POE2BRAIN_PRICE_SNAPSHOT"]).is_file()


def test_sandbox_no_tools_mode_hides_poe2(fake_poe2: Path, filter_task: TaskSpec) -> None:
    with TrialSandbox(filter_task, poe2_bin=fake_poe2, enable_poe2=False) as sb:
        code, _out, err = sb.run_shell("poe2 --help")
        assert code == 126 and "no-tools" in err


def test_model_family_classification() -> None:
    assert classify_model_family("gemini-4-neon-high") == "Gemini"
    assert classify_model_family("gpt-6.2-astra") == "GPT"
    assert classify_model_family("claude-opus-5-5-high") == "Claude"
    assert classify_model_family("oracle") == "Oracle"


def test_stuck_diagnostics_catches_loops_and_missing_files(fake_poe2: Path, filter_task: TaskSpec) -> None:
    with TrialSandbox(filter_task, poe2_bin=fake_poe2) as sb:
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
        diag = diagnose_trial(filter_task, sb, "completed", events, ver)
        assert diag.primary_failure == "missing_deliverable"
        assert "repeated_command_loop" in diag.signals
        assert "cli_flag_confusion" in diag.signals
        assert "healed.filter" in diag.missing_deliverables


def test_render_leaderboard_markdown_with_pass_k_and_tool_lift() -> None:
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
                mode="with-poe2",
                trial_index=0,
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
                model="gpt-6.2-astra",
                family="GPT",
                mode="no-tools",
                trial_index=0,
                status="completed",
                passed=False,
                tests_passed=1,
                tests_total=5,
                partial_score=0.2,
                turns=3,
                tool_calls=3,
                elapsed_sec=8.0,
                total_tokens=2100,
                diagnostics=StuckDiagnostics(primary_failure="domain_logic_error", poe2_calls=0),
            ),
            TrialResult(
                task_id="01-pob-dewater-audit",
                pillar="Headless PoB2",
                difficulty="medium",
                model="gemini-4-neon-high",
                family="Gemini",
                mode="with-poe2",
                trial_index=0,
                status="timeout",
                passed=False,
                tests_passed=0,
                tests_total=5,
                partial_score=0.0,
                turns=6,
                tool_calls=9,
                elapsed_sec=180.0,
                total_tokens=5100,
                diagnostics=StuckDiagnostics(primary_failure="timeout", poe2_calls=2),
            ),
        ],
    )
    md = render_leaderboard_markdown(run)
    assert "Overall Model Leaderboard" in md
    assert "Tool-Lift Ablation" in md
    assert "Cond. Pass (No-TO)" in md
    assert "gpt-6.2-astra" in md
    assert "gemini-4-neon-high" in md
    assert "Stuck-Mode & Failure Taxonomy" in md
    assert "Pass^k" not in md
    assert "| `gemini-4-neon-high` | TO |" in md

    # A passing timeout counts as a pass. Only tasks with all k trials count for Pass^k.
    run.task_ids.append("02-other")
    run.trials.append(run.trials[0].model_copy(update={"trial_index": 1, "status": "timeout"}))
    run.trials.append(
        run.trials[2].model_copy(
            update={"task_id": "02-other", "model": "gpt-6.2-astra", "family": "GPT"}
        )
    )
    md = render_leaderboard_markdown(run)
    assert "**2/3 (66.7%)** | 100.0% (k=2) | 100.0% | 0 | 1 |" in md
    assert "**0/1 (0.0%)** | — | 0.0% | 0 | 1 |" in md
    assert "| `gpt-6.2-astra` | 2/2 | TO |" in md


def test_scrub_and_exporters(tmp_path: Path, filter_task: TaskSpec) -> None:
    run = BenchmarkRun(
        created_at="2026-12-03T00:00:00Z",
        base_url="http://127.0.0.1:8000/v1",
        models=["gpt-6-astra"],
        task_ids=["09-filter-doctor-heal"],
        trials=[
            TrialResult(
                task_id="09-filter-doctor-heal",
                pillar="Loot Filters",
                difficulty="easy",
                model="gpt-6-astra",
                family="GPT",
                status="completed",
                passed=False,
                tests_passed=0,
                tests_total=3,
                partial_score=0.0,
                turns=2,
                tool_calls=1,
                elapsed_sec=5.0,
                verifier=VerifierResult(
                    passed=False,
                    tests_passed=0,
                    tests_total=3,
                    partial_score=0.0,
                    elapsed_sec=0.2,
                    checks=[
                        VerifierCheck(
                            nodeid="test_outputs.py::test_x",
                            name="test_x",
                            outcome="failed",
                            message="Missing /var/folders/aa/bb/T/poebench_09-filter_123/workspace/healed.filter for /Users/alice/foo",
                        )
                    ],
                ),
                events=[
                    ToolEvent(turn=1, tool="run_command", arguments={"command": "ls /Users/alice"}, output_preview="ok")
                ],
            )
        ],
    )
    clean = scrub_run(run, drop_events=True)
    assert clean.base_url == ""
    assert clean.trials[0].events == []
    msg = clean.trials[0].verifier.checks[0].message  # type: ignore[union-attr]
    assert "/var/folders/" not in msg
    assert "/Users/alice" not in msg
    assert "/workspace/healed.filter" in msg

    assert scrub_run(run).trials[0].events[0].arguments == {"command": "ls /home/user"}
    assert run.trials[0].events[0].arguments == {"command": "ls /Users/alice"}
    harbor_dir = export_harbor_tasks([filter_task], tmp_path / "harbor")
    assert (harbor_dir / "09-filter-doctor-heal" / "task.toml").is_file()
    assert (harbor_dir / "09-filter-doctor-heal" / "environment" / "Dockerfile").is_file()

    hf_dir = export_hf_dataset([filter_task], {"sample": run}, tmp_path / "hf")
    assert (hf_dir / "data" / "tasks.jsonl").is_file()
    row = json.loads((hf_dir / "data" / "sample.jsonl").read_text(encoding="utf-8"))
    assert row["task_id"] == filter_task.id and row["tests_total"] == 3
    assert {"events", "verifier", "base_url", "error", "final_message"}.isdisjoint(row)
    assert (hf_dir / "README.md").is_file()
