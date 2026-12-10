from __future__ import annotations

import json
import os
import subprocess

from reel_generator import claude_cli


def test_claude_runs_text_only_in_isolated_safe_mode(monkeypatch, config, tmp_path) -> None:
    captured = {}

    def fake_run(command, prompt, *, cwd, env, timeout):
        captured.update(command=command, prompt=prompt, cwd=cwd, env=env, timeout=timeout)
        payload = {
            "result": "structured output",
            "structured_output": {"ok": True},
            "model": "sonnet",
            "session_id": "s",
        }
        return subprocess.CompletedProcess(command, 0, stdout=json.dumps(payload).encode(), stderr=b"")

    monkeypatch.setattr(claude_cli, "find_claude_executable", lambda: "/usr/bin/claude")
    monkeypatch.setattr(claude_cli, "_run", fake_run)
    monkeypatch.setenv("PEXELS_API_KEY", "must-not-leak")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "claude-login-token")
    response = claude_cli.call_claude(
        "return json",
        config,
        purpose="test",
        audit_dir=tmp_path,
        json_schema={
            "type": "object",
            "properties": {"ok": {"type": "boolean"}},
            "required": ["ok"],
        },
    )

    assert json.loads(response.text) == {"ok": True}
    assert response.structured_output == {"ok": True}
    assert "--tools" in captured["command"]
    assert "" in captured["command"]
    assert "--disallowedTools" not in captured["command"]
    assert captured["command"][captured["command"].index("--allowedTools") + 1] == "StructuredOutput"
    assert "--safe-mode" in captured["command"]
    assert "--no-chrome" in captured["command"]
    assert "--json-schema" in captured["command"]
    assert "--no-session-persistence" in captured["command"]
    assert captured["cwd"] != os.getcwd()
    assert "PEXELS_API_KEY" not in captured["env"]
    assert captured["env"]["CLAUDE_CODE_OAUTH_TOKEN"] == "claude-login-token"
    assert (tmp_path / "model_audit.jsonl").is_file()
