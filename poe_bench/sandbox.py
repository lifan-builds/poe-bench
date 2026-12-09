# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Isolated per-trial workspace, poe2 CLI shim, host-source guard, and Docker backend."""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import stat
import subprocess
import tempfile
from pathlib import Path

from poe_bench.models import SandboxBackend, TaskSpec
from poe_bench.registry import REPO_ROOT

_HOST_INSPECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"/poe2brain/src/", re.IGNORECASE),
    re.compile(r"poe-bench/tasks/.*/(?:tests|solution)", re.IGNORECASE),
    re.compile(r"which\s+poe2|command\s+-v\s+poe2", re.IGNORECASE),
    re.compile(r"import\s+poe2brain|from\s+poe2brain", re.IGNORECASE),
)


def resolve_poe2_bin(explicit: str | None = None) -> Path:
    """Locate the poe2brain CLI binary (`poe2`) preserving virtualenv path."""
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


def resolve_price_snapshot() -> Path:
    """Locate the pinned offline crafting price snapshot bundled with PoE-Bench."""
    env_path = os.environ.get("POE2BRAIN_PRICE_SNAPSHOT")
    if env_path:
        return Path(env_path).expanduser().resolve()
    return (Path(__file__).resolve().parent / "data" / "price_snapshot.json").resolve()


class TrialSandbox:
    """Isolated per-trial execution environment mirroring Terminal-Bench task isolation."""

    def __init__(
        self,
        task: TaskSpec,
        poe2_bin: Path | None = None,
        *,
        enable_poe2: bool = True,
        strict_isolation: bool = True,
        backend: SandboxBackend = "local",
        docker_image: str = "poe-bench:latest",
    ) -> None:
        self.task = task
        self.enable_poe2 = enable_poe2
        self.strict_isolation = strict_isolation
        self.backend = backend
        self.docker_image = docker_image
        self.poe2_bin = resolve_poe2_bin(str(poe2_bin) if poe2_bin else None)
        self.poe2_python = resolve_poe2_python(self.poe2_bin)
        self.pob2_dir = resolve_pob2_dir()
        self.price_snapshot = resolve_price_snapshot()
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

        if self.enable_poe2:
            shim = self.bin_dir / "poe2"
            shim.write_text(
                f'#!/usr/bin/env sh\nexec "{self.poe2_bin}" "$@"\n',
                encoding="utf-8",
            )
            shim.chmod(shim.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    def build_env(self, include_verifier_vars: bool = False) -> dict[str, str]:
        """Construct clean isolated environment variables for agent or verifier processes."""
        raw_path = os.environ.get("PATH", "/usr/bin:/bin")
        poe2_dir_str = str(self.poe2_bin.parent)
        if not self.enable_poe2 and not include_verifier_vars:
            path_parts = [p for p in raw_path.split(":") if p and p != poe2_dir_str]
            effective_path = ":".join(path_parts)
        else:
            effective_path = f"{self.bin_dir}:{raw_path}"

        env = {
            "HOME": os.environ.get("HOME", str(Path.home())),
            "USER": os.environ.get("USER", "agent"),
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "TERM": "dumb",
            "PATH": effective_path,
            "POE2BRAIN_CACHE_DIR": str(self.cache_dir),
            "POE2BRAIN_POB2_DIR": str(self.pob2_dir),
            "POE2BRAIN_PRICE_SNAPSHOT": str(self.price_snapshot),
            "POE2BRAIN_NO_UPDATE_CHECK": "1",
            "POE2BRAIN_NO_AUTO_UPDATE": "1",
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

    def _check_command_isolation(self, command: str) -> str | None:
        if not self.strict_isolation:
            return None
        for pat in _HOST_INSPECTION_PATTERNS:
            if pat.search(command):
                return (
                    "ERROR: Sandbox isolation policy blocks inspecting host `poe2brain` source, "
                    "Python internals, or task verifier files. Use only workspace files and the `poe2` CLI."
                )
        if not self.enable_poe2 and re.search(r"(?:^|[;&|(\s])poe2(?:\s|$)", command):
            return "ERROR: `poe2` is unavailable in `no-tools` evaluation mode."
        return None

    def run_shell(
        self,
        command: str,
        timeout_sec: int = 90,
        *,
        bypass_isolation: bool = False,
    ) -> tuple[int, str, str]:
        """Run a shell command inside the isolated workspace (local or Docker container)."""
        if not bypass_isolation:
            violation = self._check_command_isolation(command)
            if violation:
                return 126, "", violation

        if self.backend == "docker" and not bypass_isolation:
            return self._run_docker_shell(command, timeout_sec=timeout_sec)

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
            out = (
                exc.stdout.decode("utf-8", errors="replace")
                if isinstance(exc.stdout, bytes)
                else (exc.stdout or "")
            )
            err = (
                exc.stderr.decode("utf-8", errors="replace")
                if isinstance(exc.stderr, bytes)
                else (exc.stderr or "")
            )
            return -1, out, f"{err}\n[COMMAND TIMED OUT after {timeout_sec}s]".strip()

    def _run_docker_shell(self, command: str, timeout_sec: int = 90) -> tuple[int, str, str]:
        docker_bin = shutil.which("docker")
        if not docker_bin:
            return 127, "", "ERROR: `docker` executable not found on PATH for --backend docker."
        cmd = [
            docker_bin,
            "run",
            "--rm",
            "--network",
            "none",
            "-v",
            f"{self.workspace_dir}:/workspace:rw",
            "-v",
            f"{self.cache_dir}:/tmp/poe2_cache:rw",
            "-e",
            "POE2BRAIN_CACHE_DIR=/tmp/poe2_cache",
            "-e",
            "POE2BRAIN_NO_UPDATE_CHECK=1",
            "-e",
            "POE2BRAIN_NO_AUTO_UPDATE=1",
            "-w",
            "/workspace",
            self.docker_image,
            "bash",
            "-lc",
            command,
        ]
        try:
            proc = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout_sec)
            return proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            out = (
                exc.stdout.decode("utf-8", errors="replace")
                if isinstance(exc.stdout, bytes)
                else (exc.stdout or "")
            )
            err = (
                exc.stderr.decode("utf-8", errors="replace")
                if isinstance(exc.stderr, bytes)
                else (exc.stderr or "")
            )
            return -1, out, f"{err}\n[DOCKER COMMAND TIMED OUT after {timeout_sec}s]".strip()

    def _terminate_trial_daemons(self) -> None:
        """Cleanly reap any PoB2 socket daemon / LuaJIT process spawned for this trial's cache."""
        pids: set[int] = set()
        for pid_file in self.cache_dir.glob("*.pid"):
            try:
                val = int(pid_file.read_text(encoding="utf-8").strip())
                if val > 1:
                    pids.add(val)
            except (OSError, ValueError):
                pass
        for name in ("pob2_daemon.tcp.json", "pob2_daemon.json", "daemon.json"):
            meta_file = self.cache_dir / name
            if meta_file.is_file():
                try:
                    data = json.loads(meta_file.read_text(encoding="utf-8"))
                    for key in ("pid", "daemon_pid", "luajit_pid", "child_pid"):
                        val = data.get(key)
                        if isinstance(val, int) and val > 1:
                            pids.add(val)
                except (OSError, json.JSONDecodeError, ValueError, TypeError, AttributeError):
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
