from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Iterable


class PipelineError(RuntimeError):
    pass


class QualityGateError(PipelineError):
    pass


def inject_truststore() -> None:
    """Trust the OS certificate store for outbound TLS.

    Managed networks terminate TLS with a corporate CA that is present in the
    system store but not in certifi's bundle. Without this, Edge TTS and the
    Pexels downloads fail with CERTIFICATE_VERIFY_FAILED. Safe to call repeatedly.
    """
    try:
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass


def slugify(value: str, max_length: int = 72) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return (value[:max_length].rstrip("-") or "reel")


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def atomic_json(path: str | Path, payload: Any) -> None:
    path = Path(path)
    ensure_dir(path.parent)
    tmp = path.with_suffix(path.suffix + ".tmp")
    if hasattr(payload, "model_dump"):
        payload = payload.model_dump(mode="json")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def which(name: str) -> str | None:
    result = shutil.which(name)
    if result:
        return result
    root = Path.cwd()
    patterns = [
        f"tools/ffmpeg/**/bin/{name}.exe",
        f"tools/ffmpeg/**/{name}.exe",
        f"tools/**/{name}.exe",
    ]
    for pattern in patterns:
        hits = list(root.glob(pattern))
        if hits:
            return str(hits[0].resolve())
    return None


def run(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: dict[str, str] | None = None,
    timeout: int | float | None = None,
    capture: bool = True,
    check: bool = True,
    input: str | None = None,
) -> subprocess.CompletedProcess[str]:
    kwargs: dict[str, Any] = {
        "cwd": str(cwd) if cwd else None,
        "env": env,
        "timeout": timeout,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "check": False,
    }
    if input is not None:
        kwargs["input"] = input
    if capture:
        kwargs.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    proc = subprocess.run(command, **kwargs)
    if check and proc.returncode != 0:
        out = (proc.stdout or "")[-3000:]
        err = (proc.stderr or "")[-5000:]
        raise PipelineError(
            f"Command failed ({proc.returncode}): {' '.join(command)}\n{out}\n{err}"
        )
    return proc


def ffprobe(path: str | Path) -> dict[str, Any]:
    executable = which("ffprobe")
    if not executable:
        raise PipelineError("ffprobe is not available")
    proc = run(
        [
            executable,
            "-v", "error",
            "-show_streams",
            "-show_format",
            "-of", "json",
            str(path),
        ]
    )
    return json.loads(proc.stdout or "{}")


def media_duration(path: str | Path) -> float:
    info = ffprobe(path)
    value = (info.get("format") or {}).get("duration")
    if value is not None:
        return float(value)
    durations = [float(s.get("duration", 0) or 0) for s in info.get("streams", [])]
    return max(durations, default=0.0)


def safe_env(keep_auth: bool = True) -> dict[str, str]:
    allowed = {
        "PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP",
        "HOME", "USERPROFILE", "USERNAME", "HOMEDRIVE", "HOMEPATH", "APPDATA", "LOCALAPPDATA", "LANG", "LC_ALL",
        "TERM", "COLORTERM", "CLAUDE_CONFIG_DIR",
    }
    if keep_auth:
        allowed |= {k for k in os.environ if k.startswith("ANTHROPIC_")}
    return {k: v for k, v in os.environ.items() if k in allowed}


def evenly_spaced(total: float, count: int, margin: float = 0.05) -> list[float]:
    if count <= 1:
        return [max(0.0, total / 2)]
    lo = total * margin
    hi = total * (1 - margin)
    step = (hi - lo) / (count - 1)
    return [lo + i * step for i in range(count)]


def retry(operation, attempts: int = 3, delay: float = 1.0):
    last = None
    for idx in range(attempts):
        try:
            return operation()
        except Exception as exc:  # noqa: BLE001
            last = exc
            if idx + 1 < attempts:
                time.sleep(delay * (idx + 1))
    raise last  # type: ignore[misc]


def temp_directory(prefix: str = "reel-"):
    return tempfile.TemporaryDirectory(prefix=prefix)
