# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe-bench; Section 7 attribution terms in ATTRIBUTION.md.
"""Model-agnostic OpenAI-compatible ReAct tool-calling agent harness for PoE-Bench."""

from __future__ import annotations

import json
import time
from typing import Any

import httpx

from poe_bench.models import TaskSpec, ToolEvent
from poe_bench.sandbox import TrialSandbox

SYSTEM_PROMPT = """You are an autonomous AI agent solving a Path of Exile 2 (PoE2) engineering and analysis task in an isolated workspace.

Environment & Tools:
- Your current working directory is the task workspace containing all required input files.
- The `poe2` CLI (`poe2brain`, offline PoE2 gamedata + headless LuaJIT Path of Building 2 + ModPoolEngine + FilterValidator + PoE2 Regex Engine) is installed on `PATH`.
- Use `poe2 --help` and `poe2 <subcommand> --help` to discover exact commands and flags. Prefer `--json` output and batch multiple commands or Python processing into compact shell calls to stay well within turn and time budgets.
- Keep context lean by redirecting verbose `--json` outputs to temp files and slicing with Python rather than dumping huge payloads to stdout; once all required constraints and deliverables are verified, finish promptly.
- All tasks are 100% offline. Do NOT rely on pretrained memory or PoE1 rules when `poe2` can compute or verify exact PoE2 game mechanics, PoB2 stats, crafting probabilities, filter rules, or localized names.
- Produce every requested deliverable file in the workspace with the exact filename and schema specified in the task instruction. Verify your outputs before finishing.
"""

NO_TOOLS_SYSTEM_PROMPT = """You are solving a Path of Exile 2 (PoE2) engineering and analysis task in an isolated workspace WITHOUT access to `poe2` (`poe2brain`), external game-data tools, or the internet.

Environment:
- Your current working directory is the task workspace containing all required input files.
- You may read workspace files and run standard Python 3 / Unix utilities via `run_command`, but `poe2` is NOT available.
- Produce every requested deliverable file in the workspace with the exact filename and schema specified in the task instruction using your best Path of Exile 2 knowledge and careful inspection of the workspace files.
"""

TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": (
                "Run a bash command inside the task workspace. `poe2` CLI and `python3` are on PATH. "
                "Returns exit_code, stdout, and stderr (truncated if very large)."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "Shell command to execute in the workspace directory.",
                    },
                    "timeout_sec": {
                        "type": "integer",
                        "description": "Per-command timeout in seconds (default 90, max 180).",
                    },
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read lines from a text file inside the workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path inside the workspace.",
                    },
                    "start_line": {
                        "type": "integer",
                        "description": "1-indexed start line (default 1).",
                    },
                    "end_line": {
                        "type": "integer",
                        "description": "1-indexed inclusive end line (default 250).",
                    },
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create or overwrite a text file inside the workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path inside the workspace.",
                    },
                    "content": {
                        "type": "string",
                        "description": "Full text content to write.",
                    },
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and directories inside the workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative directory inside workspace (default '.').",
                    }
                },
            },
        },
    },
]


def _truncate(text: str, max_chars: int = 14000) -> str:
    if len(text) <= max_chars:
        return text
    head = int(max_chars * 0.65)
    tail = max_chars - head - 80
    return (
        text[:head]
        + f"\n... [TRUNCATED {len(text) - head - tail} chars; pipe through python3/jq to filter] ...\n"
        + text[-tail:]
    )


def _execute_tool(
    sandbox: TrialSandbox,
    name: str,
    args: dict[str, Any],
) -> tuple[str, int | None, bool]:
    """Execute one agent tool call inside the isolated sandbox."""
    if name == "run_command":
        cmd = str(args.get("command", "")).strip()
        if not cmd:
            return "ERROR: missing required `command` argument.", 2, True
        timeout = min(max(int(args.get("timeout_sec") or 90), 5), 180)
        rc, stdout, stderr = sandbox.run_shell(cmd, timeout_sec=timeout)
        parts = [f"exit_code: {rc}"]
        if stdout:
            parts.append(f"stdout:\n{_truncate(stdout, 12000)}")
        if stderr:
            parts.append(f"stderr:\n{_truncate(stderr, 3000)}")
        return "\n".join(parts), rc, rc != 0

    if name == "read_file":
        rel = str(args.get("path", ""))
        try:
            target = sandbox.resolve_workspace_path(rel)
            if not target.is_file():
                return f"ERROR: file not found: {rel}", None, True
            lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
            start = max(int(args.get("start_line") or 1), 1)
            end = min(int(args.get("end_line") or 250), len(lines))
            chunk = "\n".join(f"{i}: {lines[i - 1]}" for i in range(start, end + 1))
            header = f"File: {rel} (lines {start}-{end} of {len(lines)})"
            return f"{header}\n{_truncate(chunk, 14000)}", None, False
        except Exception as exc:
            return f"ERROR: {exc}", None, True

    if name == "write_file":
        rel = str(args.get("path", ""))
        content = args.get("content")
        if content is None:
            return "ERROR: missing required `content` argument.", None, True
        try:
            target = sandbox.resolve_workspace_path(rel)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(str(content), encoding="utf-8")
            return f"Wrote {len(str(content))} chars to {rel}", None, False
        except Exception as exc:
            return f"ERROR: {exc}", None, True

    if name == "list_files":
        rel = str(args.get("path") or ".")
        try:
            target = sandbox.resolve_workspace_path(rel)
            if not target.is_dir():
                return f"ERROR: directory not found: {rel}", None, True
            rows: list[str] = []
            for p in sorted(target.rglob("*")):
                if p.name.startswith("."):
                    continue
                rel_p = p.relative_to(sandbox.workspace_dir)
                kind = "dir" if p.is_dir() else f"{p.stat().st_size}B"
                rows.append(f"{rel_p} ({kind})")
                if len(rows) >= 200:
                    rows.append("... [truncated]")
                    break
            return "\n".join(rows) if rows else "(empty directory)", None, False
        except Exception as exc:
            return f"ERROR: {exc}", None, True

    return f"ERROR: unknown tool `{name}`", None, True


def run_agent_loop(
    task: TaskSpec,
    sandbox: TrialSandbox,
    *,
    model: str,
    base_url: str,
    api_key: str,
    mode: str = "with-poe2",
    max_turns: int | None = None,
    timeout_sec: int | None = None,
    timeout_scale: float = 1.0,
    request_timeout_sec: float = 150.0,
) -> dict[str, Any]:
    """Run a multi-turn OpenAI-compatible tool-calling agent inside `sandbox`."""
    instruction = task.instruction_path.read_text(encoding="utf-8").strip()
    ws_files = sorted(
        str(p.relative_to(sandbox.workspace_dir))
        for p in sandbox.workspace_dir.rglob("*")
        if p.is_file()
    )
    user_prompt = (
        f"# Task: {task.title} (`{task.id}`)\n\n"
        f"Workspace files staged in current directory: {', '.join(f'`{f}`' for f in ws_files) or '(none)'}\n\n"
        f"{instruction}"
    )

    sys_prompt = NO_TOOLS_SYSTEM_PROMPT if mode == "no-tools" else SYSTEM_PROMPT
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_prompt},
    ]

    turn_limit = max_turns or task.max_turns
    wall_limit = timeout_sec or int(round(task.timeout_sec * timeout_scale))
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    req_model = model
    reasoning_effort: str | None = None
    model_lower = model.lower()
    if model_lower.startswith("gpt-"):
        for eff in ("max", "xhigh", "high", "medium", "low"):
            if model_lower.endswith(f"-{eff}"):
                req_model = model[: -(len(eff) + 1)]
                reasoning_effort = eff
                break
        if "127.0.0.1" in url or "localhost" in url:
            headers["X-Quotaswitch-Auth"] = "oauth"

    t0 = time.monotonic()
    llm_wait_sec = 0.0
    tool_exec_sec = 0.0
    events: list[ToolEvent] = []
    prompt_tokens = 0
    completion_tokens = 0
    total_tokens = 0
    final_message = ""
    status = "completed"
    error_msg = ""
    turns_used = 0

    with httpx.Client(timeout=request_timeout_sec) as client:
        for turn in range(1, turn_limit + 1):
            if time.monotonic() - t0 >= wall_limit:
                status = "timeout"
                error_msg = f"Wall-clock timeout exceeded ({wall_limit}s)"
                break
            turns_used = turn

            payload: dict[str, Any] = {
                "model": req_model,
                "messages": messages,
                "tools": TOOLS_SCHEMA,
                "tool_choice": "auto",
            }
            if reasoning_effort:
                payload["reasoning_effort"] = reasoning_effort
            llm_t0 = time.monotonic()
            resp_data = _post_with_retry(client, url, headers, payload)
            llm_wait_sec += time.monotonic() - llm_t0
            if isinstance(resp_data, str):
                status = "api_error"
                error_msg = resp_data
                break

            usage = resp_data.get("usage") or {}
            prompt_tokens += int(usage.get("prompt_tokens") or 0)
            completion_tokens += int(usage.get("completion_tokens") or 0)
            total_tokens += int(usage.get("total_tokens") or 0)

            choices = resp_data.get("choices") or []
            if not choices:
                status = "api_error"
                error_msg = f"Empty choices from model: {json.dumps(resp_data)[:300]}"
                break

            msg = choices[0].get("message") or {}
            tool_calls = msg.get("tool_calls") or []
            raw_content = msg.get("content")

            assistant_msg: dict[str, Any] = {
                "role": "assistant",
                "content": raw_content if raw_content is not None else (None if tool_calls else ""),
            }
            if tool_calls:
                assistant_msg["tool_calls"] = tool_calls
            messages.append(assistant_msg)

            if not tool_calls:
                final_message = str(raw_content or "").strip()
                status = "completed"
                break

            for idx_tc, tc in enumerate(tool_calls):
                if time.monotonic() - t0 >= wall_limit:
                    status = "timeout"
                    error_msg = f"Wall-clock timeout exceeded ({wall_limit}s)"
                    break
                fn = tc.get("function") or {}
                fn_name = str(fn.get("name") or "")
                raw_args = fn.get("arguments") or "{}"
                tc_id = tc.get("id") or f"call_{turn}_{len(events)}"
                try:
                    parsed_args = (
                        json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
                    )
                    if not isinstance(parsed_args, dict):
                        parsed_args = {}
                except json.JSONDecodeError as exc:
                    parsed_args = {"_raw": str(raw_args)[:500]}
                    tool_out = f"ERROR: invalid JSON tool arguments: {exc}"
                    rc, is_err = None, True
                    dt_call = 0.0
                else:
                    tc_t0 = time.monotonic()
                    tool_out, rc, is_err = _execute_tool(sandbox, fn_name, parsed_args)
                    dt_call = round(time.monotonic() - tc_t0, 2)
                    tool_exec_sec += dt_call

                events.append(
                    ToolEvent(
                        turn=turn,
                        tool=fn_name,
                        arguments=parsed_args,
                        exit_code=rc,
                        elapsed_sec=dt_call,
                        output_preview=tool_out[:400],
                        is_error=is_err,
                    )
                )
                content_out = tool_out
                if idx_tc == len(tool_calls) - 1:
                    turns_left = turn_limit - turn
                    sec_left = max(0.0, wall_limit - (time.monotonic() - t0))
                    if turns_left <= 5 or sec_left <= 75.0:
                        content_out = (
                            f"{tool_out}\n"
                            f"[Budget Notice: {turns_left} turn(s) and ~{int(sec_left)}s remaining — "
                            f"finalize and write all required deliverables now.]"
                        )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc_id,
                        "content": content_out,
                    }
                )
            if status == "timeout":
                break
        else:
            status = "max_turns"
            error_msg = f"Reached max_turns ({turn_limit}) without final response"

    return {
        "status": status,
        "turns": turns_used,
        "tool_calls": len(events),
        "elapsed_sec": round(time.monotonic() - t0, 2),
        "llm_wait_sec": round(llm_wait_sec, 2),
        "tool_exec_sec": round(tool_exec_sec, 2),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "final_message": final_message,
        "error": error_msg,
        "events": events,
    }


def _post_with_retry(
    client: httpx.Client,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    max_attempts: int = 4,
) -> dict[str, Any] | str:
    last_err = ""
    for attempt in range(1, max_attempts + 1):
        delay = 2.0 * attempt
        try:
            resp = client.post(url, headers=headers, json=payload)
        except (httpx.UnsupportedProtocol, httpx.LocalProtocolError):
            raise
        except httpx.TimeoutException as exc:
            last_err = f"Request timeout: {exc}"
        except httpx.TransportError as exc:
            last_err = f"HTTP transport error: {exc}"
        else:
            if resp.status_code == 200:
                try:
                    data = resp.json()
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    return f"Invalid JSON response (HTTP 200): {exc}: {resp.text[:400]}"
                if not isinstance(data, dict):
                    return f"Unexpected JSON response type (HTTP 200): {type(data).__name__}"
                return data
            body = resp.text[:400]
            last_err = f"HTTP {resp.status_code}: {body}"
            if resp.status_code not in (429, 500, 502, 503, 504):
                return last_err
            delay = min(delay, 8.0)
        if attempt < max_attempts:
            time.sleep(delay)
    return last_err
