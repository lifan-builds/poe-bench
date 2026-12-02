# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds.
"""Isolated per-trial workspace, poe2 CLI shim, cache isolation, and daemon cleanup."""

from __future__ import annotations

import json
import os
import shutil
import signal
import stat
import subprocess
import tempfile
from pathlib import Path

from poe_bench.models import TaskSpec
from poe_bench.registry import REPO_ROOT


def resolve_poe2_bin(explicit: str | None = None) -> Path:
    """Locate the poe2brain CLI binary (`poe2`)."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    env_bin = os.environ.get("POE_BENCH_POE2_BIN")
    if env_bin:
        candidates.append(Path(env_bin).expanduser())
    sibling = REPO_ROOT.parent / "poe2brain" / ".venv" / "bin" / "poe2"
    candidates.append(sibling)
    on_path = shutil.which("poe2")
    if on_path:
        candidates.append(Path(on_path))

    for cand in candidates:
        if cand.is_file() and os.access(cand, os.X_OK):
            return Path(os.path.abspath(cand))
    raise FileNotFoundError(
        "Could not locate executable `poe2` binary. Install poe2brain or set POE_BENCH_POE2_BIN."
    )


def resolve_poe2_python(poe2_bin: Path) -> Path:
    """Locate the Python interpreter belonging to the poe2brain installation (preserving venv symlink)."""
    sibling_py = poe2_bin.parent / "python"
    if sibling_py.is_file() and os.access(sibling_py, os.X_OK):
        return Path(os.path.abspath(sibling_py))
    sibling_py3 = poe2_bin.parent / "python3"
    if sibling_py3.is_file() and os.access(sibling_py3, os.X_OK):
        return Path(os.path.abspath(sibling_py3))
    return Path(shutil.which("python3") or "python3")


def resolve_pob2_dir() -> Path:
    """Locate the pre-bootstrapped read-only PathOfBuilding-PoE2 runtime directory."""
    env_dir = os.environ.get("POE2BRAIN_POB2_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return (Path.home() / ".cache" / "poe2brain" / "pob2").resolve()


class TrialSandbox:
    """Isolated per-trial execution environment mirroring Terminal-Bench task isolation."""

    def __init__(self, task: TaskSpec, poe2_bin: Path | None = None) -> None:
        self.task = task
        self.poe2_bin = resolve_poe2_bin(str(poe2_bin) if poe2_bin else None)
        self.poe2_python = resolve_poe2_python(self.poe2_bin)
        self.pob2_dir = resolve_pob2_dir()
        self.root = Path(tempfile.mkdtemp(prefix=f"poebench_{task.id}_"))
        self.workspace_dir = self.root / "workspace"
        self.cache_dir = self.root / "poe2_cache"
        self.bin_dir = self.root / "bin"
        self._closed = False
        self._setup()

    def _setup(self) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.bin_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(self.task.workspace_dir, self.workspace_dir)

        # Create clean `poe2` shim on PATH pointing to the real binary.
        shim = self.bin_dir / "poe2"
        shim.write_text(
            f"#!/usr/bin/env sh\nexec \"{self.poe2_bin}\" \"$@\"\n",
            encoding="utf-8",
        )
        shim.chmod(shim.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    def build_env(self, include_verifier_vars: bool = False) -> dict[str, str]:
        """Construct clean isolated environment variables for agent or verifier processes."""
        base_path = os.environ.get("PATH", "/usr/bin:/bin")
        env = {
            "HOME": os.environ.get("HOME", str(Path.home())),
            "USER": os.environ.get("USER", "agent"),
            "LANG": "en_US.UTF-8",
            "LC_ALL": "en_US.UTF-8",
            "TERM": "dumb",
            "PATH": f"{self.bin_dir}:{self.poe2_bin.parent}:{base_path}",
            "POE2BRAIN_CACHE_DIR": str(self.cache_dir),
            "POE2BRAIN_POB2_DIR": str(self.pob2_dir),
            "POE2BRAIN_DISABLE_UPDATE_CHECK": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        if include_verifier_vars:
            env["POE_BENCH_WORKSPACE"] = str(self.workspace_dir)
            env["POE_BENCH_TASK_ID"] = self.task.id
            env["POE_BENCH_POE2_BIN"] = str(self.poe2_bin)
        return env

    def resolve_workspace_path(self, rel_path: str) -> Path:
        """Resolve a user-supplied path strictly within the trial workspace."""
        cleaned = rel_path.strip()
        if cleaned.startswith("/workspace/"):
            cleaned = cleaned[len("/workspace/") :]
        elif cleaned == "/workspace":
            cleaned = "."
        candidate = (self.workspace_dir / cleaned).resolve()
        ws_resolved = self.workspace_dir.resolve()
        if candidate != ws_resolved and ws_resolved not in candidate.parents:
            raise PermissionError(f"Path escapes trial workspace: {rel_path}")
        return candidate

    def run_shell(self, command: str, timeout_sec: int = 90) -> tuple[int, str, str]:
        """Run a shell command inside the isolated workspace."""
        try:
            proc = subprocess.run(
                ["bash", "-lc", command],
                cwd=str(self.workspace_dir),
                env=self.build_env(include_verifier_vars=False),
                text=True,
                capture_output=True,
                timeout=timeout_sec,
            )
            return proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            out = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            return -1, out, f"{err}\n[COMMAND TIMED OUT after {timeout_sec}s]".strip()

    def _terminate_trial_daemons(self) -> None:
        """Cleanly reap any PoB2 socket daemon / LuaJIT process spawned for this trial's cache."""
        pids: set[int] = set()
        for name in ("pob2_daemon.json", "daemon.json"):
            meta_file = self.cache_dir / name
            if meta_file.is_file():
                try:
                    data = json.loads(meta_file.read_text(encoding="utf-8"))
                    for key in ("pid", "daemon_pid", "luajit_pid", "child_pid"):
                        val = data.get(key)
                        if isinstance(val, int) and val > 1:
                            pids.add(val)
                except Exception:
                    pass
        for pid in pids:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass

    def cleanup(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._terminate_trial_daemons()
        shutil.rmtree(self.root, ignore_errors=True)

    def __enter__(self) -> TrialSandbox:
        return self

    def __exit__(self, *args: object) -> None:
        self.cleanup()
