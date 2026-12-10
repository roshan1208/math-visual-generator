from __future__ import annotations

from reel_generator.config import doctor


def test_dry_run_does_not_require_live_model_packages(config) -> None:
    config["pipeline"]["mode"] = "dry-run"
    checks = {item["name"]: item for item in doctor(config)}
    assert checks["claude"]["required"] is False
    assert checks["manim"]["required"] is False
    assert checks["kokoro_onnx"]["required"] is False
    assert checks["faster_whisper"]["required"] is False
    assert checks["edge_tts"]["required"] is False
