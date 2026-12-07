# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Verify required legal files and SPDX GPL-3.0-only + Section 7 headers on tracked Python files."""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_LEGAL_FILES = (
    "LICENSE",
    "CLA.md",
    "ATTRIBUTION.md",
    "TRADEMARKS.md",
    "NOTICE",
)

EXPECTED_SPDX = "SPDX-License-Identifier: GPL-3.0-only"


def _tracked_py_files() -> list[Path]:
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files", "*.py"],
        capture_output=True,
        text=True,
        check=True,
    )
    paths = [REPO_ROOT / line for line in result.stdout.splitlines() if line.endswith(".py")]
    # Also include scripts/check_legal.py before it is staged in a working tree.
    self_path = Path(__file__).resolve()
    if self_path not in paths:
        paths.append(self_path)
    return sorted(set(paths))


def main() -> int:
    errors: list[str] = []

    for rel in REQUIRED_LEGAL_FILES:
        if not (REPO_ROOT / rel).is_file():
            errors.append(f"Missing required legal file: {rel}")

    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lic = pyproject["project"].get("license")
    lic_text = lic.get("text") if isinstance(lic, dict) else lic
    if lic_text != "GPL-3.0-only":
        errors.append(f"pyproject.toml license must be 'GPL-3.0-only', got {lic!r}")

    py_files = _tracked_py_files()
    if not py_files:
        errors.append("No tracked Python files found")
    for path in py_files:
        head = path.read_text(encoding="utf-8")[:320]
        rel = path.relative_to(REPO_ROOT).as_posix()
        if EXPECTED_SPDX not in head:
            errors.append(f"Missing '{EXPECTED_SPDX}' header: {rel}")
        if "ATTRIBUTION.md" not in head:
            errors.append(f"Missing Section 7 ATTRIBUTION.md notice: {rel}")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"Legal check passed: {len(REQUIRED_LEGAL_FILES)} required legal files present, "
        f"{len(py_files)} Python files verified ({EXPECTED_SPDX} + Section 7)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
