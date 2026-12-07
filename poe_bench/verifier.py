# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Deterministic pytest verifier for PoE-Bench task deliverables."""

from __future__ import annotations

import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from poe_bench.models import TaskSpec, VerifierCheck, VerifierResult
from poe_bench.sandbox import TrialSandbox


def run_verifier(task: TaskSpec, sandbox: TrialSandbox, timeout_sec: int = 180) -> VerifierResult:
    """Execute tasks/<id>/tests/test_outputs.py against the trial workspace."""
    t0 = time.monotonic()
    with tempfile.NamedTemporaryFile(prefix="poebench_junit_", suffix=".xml", delete=False) as tf:
        junit_path = Path(tf.name)

    cmd = [
        str(sandbox.poe2_python),
        "-m",
        "pytest",
        "--import-mode=importlib",
        str(task.tests_path),
        "-q",
        "--tb=short",
        f"--junitxml={junit_path}",
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(sandbox.workspace_dir),
            env=sandbox.build_env(include_verifier_vars=True),
            text=True,
            capture_output=True,
            timeout=timeout_sec,
        )
        elapsed = round(time.monotonic() - t0, 2)
        checks = _parse_junit(junit_path)
        if checks:
            tests_total = len(checks)
            tests_passed = sum(1 for c in checks if c.outcome == "passed")
        else:
            tests_total = 1
            tests_passed = 1 if proc.returncode == 0 else 0
            checks = [
                VerifierCheck(
                    nodeid=task.tests_path.name,
                    name="pytest_suite",
                    outcome="passed" if proc.returncode == 0 else "error",
                    message=(proc.stderr or proc.stdout)[-800:],
                )
            ]
        passed = proc.returncode == 0 and tests_total > 0 and tests_passed == tests_total
        partial = round(tests_passed / tests_total, 4) if tests_total else 0.0
        return VerifierResult(
            passed=passed,
            tests_passed=tests_passed,
            tests_total=tests_total,
            partial_score=partial,
            elapsed_sec=elapsed,
            checks=checks,
            stdout_tail=(proc.stdout or "")[-2000:],
            stderr_tail=(proc.stderr or "")[-1000:],
        )
    except subprocess.TimeoutExpired:
        return VerifierResult(
            passed=False,
            tests_passed=0,
            tests_total=1,
            partial_score=0.0,
            elapsed_sec=round(time.monotonic() - t0, 2),
            checks=[
                VerifierCheck(
                    nodeid=task.tests_path.name,
                    name="verifier_timeout",
                    outcome="error",
                    message=f"Verifier timed out after {timeout_sec}s",
                )
            ],
            stderr_tail=f"Verifier timed out after {timeout_sec}s",
        )
    finally:
        junit_path.unlink(missing_ok=True)


def _parse_junit(junit_path: Path) -> list[VerifierCheck]:
    if not junit_path.is_file() or junit_path.stat().st_size == 0:
        return []
    try:
        root = ET.parse(junit_path).getroot()
    except ET.ParseError:
        return []

    checks: list[VerifierCheck] = []
    for tc in root.iter("testcase"):
        classname = tc.attrib.get("classname", "")
        name = tc.attrib.get("name", "unknown")
        nodeid = f"{classname}::{name}" if classname else name
        failure = tc.find("failure")
        error = tc.find("error")
        skipped = tc.find("skipped")
        if failure is not None:
            msg = (failure.attrib.get("message") or failure.text or "").strip()[:500]
            checks.append(VerifierCheck(nodeid=nodeid, name=name, outcome="failed", message=msg))
        elif error is not None:
            msg = (error.attrib.get("message") or error.text or "").strip()[:500]
            checks.append(VerifierCheck(nodeid=nodeid, name=name, outcome="error", message=msg))
        elif skipped is not None:
            msg = (skipped.attrib.get("message") or skipped.text or "").strip()[:500]
            checks.append(VerifierCheck(nodeid=nodeid, name=name, outcome="skipped", message=msg))
        else:
            checks.append(VerifierCheck(nodeid=nodeid, name=name, outcome="passed", message=""))
    return checks
