"""Hardened Claude Code CLI adapter.

The reel pipeline uses the user's existing Claude Code authentication through
non-interactive print mode. Claude receives only prompt text and returns text;
it is never allowed to edit the project or execute commands.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SECRET_ENV_MARKERS = (
    "KEY",
    "TOKEN",
    "SECRET",
    "PASSWORD",
    "CREDENTIAL",
    "PEXELS",
    "YOUTUBE",
    "FAL_",
    "OPENAI",
    "ANTHROPIC_API",
)
# `--tools ""` already removes every built-in tool from the model context, which
# is all the pipeline needs. A bare "*" deny rule on top of that also blocks the
# internal tool `--json-schema` uses to return structured output, and deny rules
# win over allow rules, so the schema call must be re-permitted this way.
STRUCTURED_OUTPUT_TOOL = "StructuredOutput"


class ClaudeCodeError(RuntimeError):
    """Raised when Claude Code is unavailable or returns an unusable result."""


@dataclass(frozen=True)
class ClaudeResponse:
    text: str
    structured_output: Any | None = None
    model: str | None = None
    session_id: str | None = None
    duration_ms: int | None = None
    cost_usd: float | None = None


def find_claude_executable() -> str | None:
    """Return the Claude Code executable if it is on PATH."""
    return shutil.which("claude") or shutil.which("claude.cmd")


def claude_available() -> bool:
    return find_claude_executable() is not None


def claude_auth_status(timeout: int = 15) -> tuple[bool, str]:
    """Check the CLI login without exposing account details."""
    executable = find_claude_executable()
    if executable is None:
        return False, "not found on PATH"
    try:
        with tempfile.TemporaryDirectory(prefix="reel-claude-auth-") as isolated_dir:
            result = subprocess.run(
                [executable, "auth", "status"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=isolated_dir,
                env=_scrubbed_environment(),
                timeout=timeout,
                check=False,
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"authentication check failed: {exc}"
    if result.returncode == 0:
        return True, "installed and authenticated"
    return False, "installed but not authenticated; run `claude auth login`"



def call_claude(
    prompt: str,
    config: dict,
    *,
    purpose: str,
    audit_dir: str | Path | None = None,
    json_schema: dict[str, Any] | None = None,
) -> ClaudeResponse:
    """Run ``claude -p`` safely and return the model's result text.

    Prompt input is sent over stdin to avoid Windows command-line length limits.
    Claude runs in an empty temporary working directory, receives a scrubbed
    environment, is limited to one agentic turn by default, and has all common
    filesystem/network/shell tools explicitly disabled.
    """
    executable = find_claude_executable()
    if executable is None:
        raise ClaudeCodeError(
            "Claude Code CLI was not found on PATH. Install it and run `claude` once "
            "to authenticate, or select another script provider in config.yaml."
        )

    claude_cfg = config.get("claude", {})
    timeout = int(claude_cfg.get("timeout_seconds", 600))
    retries = max(1, int(claude_cfg.get("retries", 3)))
    model = str(claude_cfg.get("model", "sonnet")).strip()
    max_turns = max(1, int(claude_cfg.get("max_turns", 1)))

    base_command = [
        executable,
        "-p",
        "--output-format",
        "json",
        "--tools",
        "",
        "--disable-slash-commands",
        "--safe-mode",
        "--no-chrome",
        "--no-session-persistence",
    ]
    if model:
        base_command.extend(["--model", model])

    schema_text = None
    if json_schema and bool(claude_cfg.get("structured_output", True)):
        schema_text = json.dumps(json_schema, ensure_ascii=False, separators=(",", ":"))
        if len(schema_text) > 24_000:
            raise ClaudeCodeError(
                f"JSON schema for {purpose} is too large for a portable CLI call "
                f"({len(schema_text)} characters)"
            )

    env = _scrubbed_environment()
    last_detail = ""
    for attempt in range(retries):
        command = [*base_command, "--max-turns", str(max_turns)]
        if schema_text is not None:
            command.extend(
                ["--allowedTools", STRUCTURED_OUTPUT_TOOL, "--json-schema", schema_text]
            )
        with tempfile.TemporaryDirectory(prefix="reel-claude-") as isolated_dir:
            result = _run(
                command,
                prompt,
                cwd=isolated_dir,
                env=env,
                timeout=timeout,
            )

        if result.returncode == 0:
            try:
                response = _parse_response(result.stdout)
            except ClaudeCodeError as exc:
                last_detail = str(exc)[:1000]
            else:
                if not response.text.strip():
                    last_detail = "Claude Code returned an empty result"
                else:
                    _write_audit(
                        audit_dir,
                        purpose=purpose,
                        prompt=prompt,
                        response=response,
                    )
                    return response
        else:
            last_detail = _decode(result.stderr or result.stdout).strip()[:1000]
            # Claude Code versions predating structured CLI output can still
            # use the pipeline's local Pydantic validation and repair loop.
            if schema_text is not None and _schema_flag_is_unsupported(last_detail):
                schema_text = None
                print(
                    "  Claude Code does not support --json-schema; falling back "
                    "to local schema validation"
                )
                continue

        if attempt + 1 < retries:
            # A model that spends its first turn reasoning in prose never reaches
            # the StructuredOutput call. Retrying under the same cap just repeats
            # the same failure, so widen the budget instead.
            if _turn_budget_exhausted(last_detail):
                max_turns += 2
                print(
                    f"  Claude Code ran out of turns for {purpose}; "
                    f"retrying with --max-turns {max_turns}"
                )
            delay = min(2 ** attempt, 8)
            print(
                f"  Claude Code {purpose} attempt {attempt + 1} failed "
                f"({last_detail or 'no error output'}); retrying"
            )
            time.sleep(delay)

    raise ClaudeCodeError(
        f"Claude Code failed for {purpose} after {retries} attempt(s): "
        f"{last_detail or 'no error output'}"
    )


def _run(command: list[str], prompt: str, *, cwd: str, env: dict[str, str], timeout: int):
    try:
        return subprocess.run(
            command,
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
            env=env,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or b""
        stderr = (exc.stderr or b"") + f"\nTimed out after {timeout}s".encode()
        return subprocess.CompletedProcess(command, 124, stdout=stdout, stderr=stderr)


def _parse_response(raw_stdout: bytes) -> ClaudeResponse:
    decoded = _decode(raw_stdout).strip()
    try:
        payload: Any = json.loads(decoded)
    except json.JSONDecodeError:
        # Older CLI builds may ignore --output-format. Their stdout is still a
        # valid model response, so accept it as text.
        return ClaudeResponse(text=decoded)

    if not isinstance(payload, dict):
        return ClaudeResponse(text=decoded)
    if payload.get("is_error"):
        raise ClaudeCodeError(str(payload.get("result") or payload.get("subtype") or "Claude error"))
    structured = payload.get("structured_output")
    text = (
        json.dumps(structured, ensure_ascii=False)
        if structured is not None
        else str(payload.get("result", ""))
    )
    return ClaudeResponse(
        text=text,
        structured_output=structured,
        model=_optional_str(payload.get("model")),
        session_id=_optional_str(payload.get("session_id")),
        duration_ms=_optional_int(payload.get("duration_ms")),
        cost_usd=_optional_float(payload.get("total_cost_usd", payload.get("cost_usd"))),
    )


def _scrubbed_environment() -> dict[str, str]:
    """Keep login/runtime variables but remove application credentials."""
    allowed = {
        "PATH",
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_CACHE_HOME",
        "SHELL",
        "COMSPEC",
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "LANG",
        "LC_ALL",
        "TERM",
        "SSL_CERT_FILE",
        "SSL_CERT_DIR",
        "NODE_EXTRA_CA_CERTS",
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "NO_PROXY",
    }
    env: dict[str, str] = {}
    claude_auth_variables = {"CLAUDE_CODE_OAUTH_TOKEN"}
    for key, value in os.environ.items():
        upper = key.upper()
        # A headless Claude Code login may use this narrowly scoped token. It is
        # passed only to the isolated Claude subprocess and is never logged.
        if upper in claude_auth_variables:
            env[key] = value
            continue
        if any(marker in upper for marker in SECRET_ENV_MARKERS):
            continue
        if key in allowed or upper.startswith("CLAUDE_CODE_"):
            env[key] = value
    env.setdefault("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1")
    env.setdefault("DISABLE_AUTOUPDATER", "1")
    return env


def _write_audit(
    audit_dir: str | Path | None,
    *,
    purpose: str,
    prompt: str,
    response: ClaudeResponse,
) -> None:
    if audit_dir is None:
        return
    directory = Path(audit_dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "model_audit.jsonl"
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "provider": "claude-code",
        "purpose": purpose,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "response_sha256": hashlib.sha256(response.text.encode("utf-8")).hexdigest(),
        "structured_output": response.structured_output is not None,
        "model": response.model,
        "session_id": response.session_id,
        "duration_ms": response.duration_ms,
        "cost_usd": response.cost_usd,
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")



def _turn_budget_exhausted(detail: str) -> bool:
    lowered = detail.lower()
    return "error_max_turns" in lowered or "maximum number of turns" in lowered


def _schema_flag_is_unsupported(detail: str) -> bool:
    lowered = detail.lower()
    return "json-schema" in lowered and any(
        marker in lowered
        for marker in ("unknown", "unrecognized", "unexpected", "invalid option", "not found")
    )

def _decode(value: bytes) -> str:
    try:
        return value.decode("utf-8")
    except UnicodeDecodeError:
        return value.decode("cp1252", errors="replace")


def _optional_str(value: Any) -> str | None:
    return str(value) if value is not None else None


def _optional_int(value: Any) -> int | None:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _optional_float(value: Any) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None
