from __future__ import annotations

import json

import pytest

from reel_generator.publish import publish_video, validate_approval
from reel_generator.script_gen import _template_script


def _write_qc(run_dir, status="pass") -> None:
    (run_dir / "qc_report.json").write_text(json.dumps({"status": status}), encoding="utf-8")


def test_private_dry_run_needs_qc_but_not_approval(config, tmp_path) -> None:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    video = run_dir / "final.mp4"
    video.write_bytes(b"video")
    _write_qc(run_dir)
    script = _template_script(config)
    assert publish_video(video, script, config, privacy_status="private") is None


def test_non_private_release_requires_completed_approval(config, tmp_path) -> None:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    video = run_dir / "final.mp4"
    video.write_bytes(b"video")
    _write_qc(run_dir)
    script = _template_script(config)

    with pytest.raises(RuntimeError, match="approval.json"):
        publish_video(video, script, config, privacy_status="unlisted")

    approval = {
        "approved": True,
        "reviewer": "Senior Producer",
        "reviewed_at_utc": "2026-08-21T10:00:00+00:00",
        "release_privacy": "unlisted",
        "facts_verified": True,
        "rights_verified": True,
        "visual_qc_passed": True,
        "audio_qc_passed": True,
    }
    (run_dir / "approval.json").write_text(json.dumps(approval), encoding="utf-8")
    assert validate_approval(run_dir, "unlisted")["approved"] is True
    assert publish_video(video, script, config, privacy_status="unlisted") is None
