#!/usr/bin/env python3
"""Build a source-only release archive from an explicit allowlist."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

if __package__:
    from .scan_secrets import scan_tree
else:
    # Support the documented direct entry point: python scripts/package_release.py
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.scan_secrets import scan_tree

ALLOWED_TOP_LEVEL = {
    ".dockerignore",
    ".env.example",
    ".github",
    ".gitignore",
    "CHANGELOG.md",
    "Dockerfile",
    "README.md",
    "assets",
    "config.yaml",
    "pyproject.toml",
    "reel.bat",
    "reel.py",
    "reel_generator",
    "requirements-dev.txt",
    "requirements-hosted.txt",
    "requirements-ml.txt",
    "requirements.txt",
    "scripts",
    "tests",
}
FORBIDDEN_SUFFIXES = {
    ".bin",
    ".ckpt",
    ".flac",
    ".jpeg",
    ".jpg",
    ".m4a",
    ".mp3",
    ".mp4",
    ".onnx",
    ".otf",
    ".png",
    ".pt",
    ".pth",
    ".safetensors",
    ".ttf",
    ".wav",
    ".webp",
}
IGNORED_NAMES = {"__pycache__", ".pytest_cache", ".ruff_cache"}


def build_release(root: Path, output: Path) -> Path:
    root = root.resolve()
    output = output.resolve()
    with tempfile.TemporaryDirectory(prefix="reel-release-") as temp:
        staging = Path(temp) / "premium-reel-generator"
        staging.mkdir(parents=True)
        for name in sorted(ALLOWED_TOP_LEVEL):
            source = root / name
            if not source.exists():
                continue
            destination = staging / name
            if source.is_dir():
                shutil.copytree(source, destination, ignore=_ignore)
            else:
                shutil.copy2(source, destination)

        forbidden = [
            path.relative_to(staging)
            for path in staging.rglob("*")
            if path.is_file() and path.suffix.lower() in FORBIDDEN_SUFFIXES
        ]
        if forbidden:
            raise RuntimeError("release contains forbidden binary assets: " + ", ".join(map(str, forbidden)))
        findings = scan_tree(staging)
        if findings:
            raise RuntimeError("secret scan failed in staging:\n" + "\n".join(map(str, findings)))

        manifest = {
            "schema_version": 1,
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "files": [
                {
                    "path": str(path.relative_to(staging)).replace("\\", "/"),
                    "sha256": _sha256(path),
                    "size_bytes": path.stat().st_size,
                }
                for path in sorted(staging.rglob("*"))
                if path.is_file()
            ],
        }
        (staging / "RELEASE_MANIFEST.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        output.parent.mkdir(parents=True, exist_ok=True)
        output.unlink(missing_ok=True)
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted(staging.rglob("*")):
                if path.is_file():
                    archive.write(path, Path(staging.name) / path.relative_to(staging))
    return output


def _ignore(_directory: str, names: list[str]) -> set[str]:
    ignored = {name for name in names if name in IGNORED_NAMES or name.endswith((".pyc", ".pyo"))}
    return ignored


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--output", default="../premium-reel-generator-v2.0.0.zip")
    args = parser.parse_args()
    path = build_release(Path(args.root), Path(args.output))
    print(path)


if __name__ == "__main__":
    main()
