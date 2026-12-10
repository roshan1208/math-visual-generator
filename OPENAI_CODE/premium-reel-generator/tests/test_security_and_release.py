from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

from scripts.package_release import build_release
from scripts.scan_secrets import scan_tree


def test_secret_scanner_allows_empty_example_and_rejects_populated_env(tmp_path) -> None:
    (tmp_path / ".env.example").write_text("PEXELS_API_KEY=\n", encoding="utf-8")
    assert scan_tree(tmp_path) == []
    (tmp_path / ".env").write_text("PEXELS_API_KEY=real-secret-value\n", encoding="utf-8")
    assert scan_tree(tmp_path)


def test_release_archive_excludes_binary_assets(tmp_path) -> None:
    root = tmp_path / "project"
    (root / "reel_generator").mkdir(parents=True)
    (root / "reel_generator" / "__init__.py").write_text("", encoding="utf-8")
    (root / "README.md").write_text("ok", encoding="utf-8")
    (root / ".env.example").write_text("FAL_KEY=\n", encoding="utf-8")
    output = tmp_path / "release.zip"
    build_release(root, output)
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
    assert any(name.endswith("RELEASE_MANIFEST.json") for name in names)
    assert not any(name.endswith((".ttf", ".mp3", ".env")) for name in names)


def test_release_script_supports_documented_direct_entry_point() -> None:
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, str(root / "scripts" / "package_release.py"), "--help"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Build a source-only release archive" in result.stdout
