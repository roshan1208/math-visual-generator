#!/usr/bin/env python3
"""Fail a build when likely credentials or forbidden release files are found."""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

IGNORED_DIRECTORY_NAMES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "output",
    "videos",
    "models",
    "dist",
    "build",
}
BINARY_SUFFIXES = {
    ".7z",
    ".bin",
    ".ckpt",
    ".flac",
    ".gif",
    ".gz",
    ".jpeg",
    ".jpg",
    ".m4a",
    ".mp3",
    ".mp4",
    ".onnx",
    ".otf",
    ".pdf",
    ".png",
    ".pt",
    ".pth",
    ".safetensors",
    ".ttf",
    ".wav",
    ".webp",
    ".zip",
}
ASSIGNMENT = re.compile(
    r"(?im)^\s*(?:export\s+)?"
    r"(PEXELS_API_KEY|FAL_KEY|OPENAI_API_KEY|ANTHROPIC_API_KEY|"
    r"AWS_SECRET_ACCESS_KEY|GITHUB_TOKEN|YOUTUBE_CLIENT_SECRET|"
    r"PASSWORD|API_KEY|ACCESS_TOKEN|SECRET_KEY)"
    r"[ \t]*[:=][ \t]*[\"']?([^\s#\"']+)",
)
TOKEN_PATTERNS = {
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    "GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|github_pat)_[0-9A-Za-z_]{20,}\b"),
    "Hugging Face token": re.compile(r"\bhf_[0-9A-Za-z]{20,}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{12,}\b"),
    "AWS access key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "generic secret token": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
}
PLACEHOLDERS = {
    "",
    "changeme",
    "change-me",
    "example",
    "placeholder",
    "your-key-here",
    "your_key_here",
    "none",
    "null",
}


@dataclass(frozen=True)
class Finding:
    path: Path
    line: int
    kind: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.kind}"


def scan_tree(root: str | Path) -> list[Finding]:
    root = Path(root).resolve()
    findings: list[Finding] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in IGNORED_DIRECTORY_NAMES for part in path.parts):
            continue
        relative = path.relative_to(root)
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            findings.append(Finding(relative, 1, "environment file must not be packaged"))
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            # Release packaging separately rejects media/model/font binaries. The
            # scanner skips their contents because decoding binary bytes is noisy.
            continue
        try:
            if path.stat().st_size > 2_000_000:
                continue
            raw = path.read_bytes()
            if b"\x00" in raw:
                continue
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        for match in ASSIGNMENT.finditer(text):
            value = match.group(2).strip().strip('"\'').lower()
            if value not in PLACEHOLDERS and not value.startswith(("${", "os.environ", "env(")):
                findings.append(
                    Finding(relative, text.count("\n", 0, match.start()) + 1, f"populated {match.group(1)}")
                )
        for kind, pattern in TOKEN_PATTERNS.items():
            for match in pattern.finditer(text):
                findings.append(Finding(relative, text.count("\n", 0, match.start()) + 1, kind))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    findings = scan_tree(args.root)
    if findings:
        print("Secret scan failed:")
        for finding in findings:
            print(f"- {finding}")
        raise SystemExit(1)
    print("Secret scan passed.")


if __name__ == "__main__":
    main()
